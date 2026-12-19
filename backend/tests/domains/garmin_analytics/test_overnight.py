"""A reading belongs to a recorded interval, never just to a folder date."""

from datetime import UTC, datetime, timedelta

import pytest

from app.domains.garmin_analytics.domain.overnight import inspect_night
from app.domains.garmin_health.contracts import RunningActivitySession
from app.domains.garmin_health.contracts.overnight import OvernightFile
from app.domains.garmin_health.infra.fit_parser import overnight

START = datetime(2025, 1, 1, 23)
END = datetime(2025, 1, 2, 6)
DAY = END.date()


@pytest.fixture
def files():
    sleep = OvernightFile(
        DAY,
        "sleep",
        "SLEEP_DATA",
        [-5],
        starts=[START],
        stops=[END],
        stages=[(START, "light"), (END, "rem")],
        assessments=1,
    )
    hrv = OvernightFile(
        DAY,
        "hrv",
        "HRV_STATUS",
        [-5],
        summaries=[(END, 43)],
        samples=[(END, 200), (START, 40), (END - timedelta(minutes=5), 50)],
    )
    previous = OvernightFile(
        START.date(),
        "prev",
        "WELLNESS",
        [-5],
        samples=[(START - timedelta(seconds=1), 250), (START, 50)],
    )
    current = OvernightFile(
        DAY, "today", "WELLNESS", [-5], samples=[(END, 110), (END - timedelta(minutes=1), 60)]
    )
    return [sleep, hrv, previous, current]


def test_midnight_includes_start_and_excludes_stop_and_later_readings(files):
    night = inspect_night(DAY, files[::-1], [])
    assert night.issues == []
    assert night.hours == 7
    assert night.median_hr == 55
    assert night.garmin_hrv == 43
    assert night.average_hrv == 45
    assert [p.time for p in night.hrv] == ["23:00:00", "05:55:00"]
    assert night.heart_rate[0].x == 0
    assert {f.name for f in night.files} == {"sleep", "hrv", "prev", "today"}


@pytest.mark.parametrize(
    ("fault", "reason"),
    [
        ("missing", "No overnight"),
        ("split", "one sleep file"),
        ("extra", "one HRV file"),
        ("offset", "Multiple UTC"),
        ("duplicate", "Duplicate HRV"),
        ("unresolved", "No unique sleep"),
        ("early", "precedes"),
        ("empty", "No HRV readings"),
        ("decode", "FIT decode"),
        ("adjacent", "one sleep file"),
    ],
)
def test_withholds_ambiguous_or_unusable_measurements(files, fault, reason):
    sleep, hrv, previous, current = files
    match fault:
        case "missing":
            files.clear()
        case "split":
            files.append(sleep)
        case "adjacent":
            files.append(OvernightFile(START.date(), "extra", "SLEEP_DATA", [-5], stops=[END]))
        case "extra":
            hrv.summaries.append((END, 43))
        case "offset":
            previous.offsets = [-4]
        case "duplicate":
            hrv.samples.append((START, 45))
        case "unresolved":
            sleep.starts.clear()
        case "early":
            hrv.summaries = [(START, 43)]
        case "empty":
            hrv.samples.clear()
        case "decode":
            current.issues.append("FIT decode failed.")
    night = inspect_night(DAY, files, [])
    assert any(reason in issue for issue in night.issues)
    assert night.average_hrv is night.median_hr is night.garmin_hrv is None
    assert not night.hrv and not night.heart_rate


@pytest.mark.parametrize(
    ("start", "seconds", "blocked"),
    [
        (START - timedelta(minutes=30), 1800, False),
        (START - timedelta(minutes=30), 1801, True),
        (END, 1800, False),
        (END - timedelta(seconds=1), None, True),
        (START - timedelta(days=2), None, False),
    ],
)
def test_recorded_run_overlap(files, start, seconds, blocked):
    run = RunningActivitySession(
        id="a",
        source_file="run",
        session_date=start.date().isoformat(),
        start_time_local=start.isoformat(),
        elapsed_time_s=seconds,
    )
    assert bool(inspect_night(DAY, files, [run]).issues) is blocked


@pytest.mark.parametrize("seconds", [900, 901])
def test_run_crossing_midnight_before_sleep(files, seconds):
    sleep = files[0]
    sleep.starts = [datetime(2025, 1, 2, 0, 5)]
    sleep.stages = [(sleep.starts[0], "light"), (END, "rem")]
    run = RunningActivitySession(
        id="late",
        source_file="run",
        session_date="2025-01-01",
        start_time_local="2025-01-01T23:50:00",
        elapsed_time_s=seconds,
    )
    night = inspect_night(DAY, files, [run])
    if seconds == 900:
        assert night.issues == []
        assert night.median_hr == 60
    else:
        assert night.issues == ["A recorded run overlaps the sleep window."]
        assert night.median_hr is night.average_hrv is None
        assert not night.heart_rate and not night.hrv


def test_parser_keeps_local_events_and_file_identity_without_writes(tmp_path, monkeypatch):
    assert overnight.read_overnight_files(tmp_path, DAY) == []
    root = tmp_path / DAY.isoformat()
    root.mkdir()
    moment = datetime(2025, 1, 2, 4, tzinfo=UTC)
    stamp = int((moment - datetime(1989, 12, 31, tzinfo=UTC)).total_seconds())
    messages = {
        "1_WELLNESS.fit": {
            "monitoring_info_mesgs": [{"timestamp": moment, "local_timestamp": stamp - 18000}],
            "monitoring_mesgs": [
                {"timestamp": moment},
                {"timestamp_16": stamp & 65535, "heart_rate": 52},
            ],
        },
        "2_SLEEP_DATA.fit": {
            "event_mesgs": [
                {"event": 74, "event_type": "start", "timestamp": moment},
                {"event": 74, "event_type": "stop", "timestamp": moment + timedelta(hours=7)},
            ],
            "sleep_level_mesgs": [{"timestamp": moment, "sleep_level": "light"}],
            "sleep_assessment_mesgs": [{}],
        },
        "3_HRV_STATUS.fit": {
            "hrv_status_summary_mesgs": [
                {"timestamp": moment + timedelta(hours=7), "last_night_average": 45}
            ],
            "hrv_value_mesgs": [{"timestamp": moment, "value": 43}],
        },
    }
    for name in messages:
        (root / name).touch()
    monkeypatch.setattr(overnight, "decode_fit_file", lambda p: messages[p.name])
    files = overnight.read_overnight_files(tmp_path, DAY)
    assert files[0].samples == [(START, 52)]
    assert files[1].starts == [START] and files[1].stops == [END]
    assert files[2].summaries == [(END, 45)]
    assert inspect_night(DAY, files, []).average_hrv == 43
    assert files == overnight.read_overnight_files(tmp_path, DAY)
    (root / "4_HRV_STATUS.fit").touch()
    assert overnight.read_overnight_files(tmp_path, DAY)[-1].issues == ["FIT decode failed."]
    (root / "1_WELLNESS.fit").unlink()
    assert all(
        "No local offset markers." in f.issues or "FIT decode failed." in f.issues
        for f in overnight.read_overnight_files(tmp_path, DAY)
    )


def test_trace_http_reads_only_selected_window(monkeypatch, files):
    from fastapi.testclient import TestClient

    from app.bootstrap.container import AppContainer
    from app.main import app

    monkeypatch.setattr(
        AppContainer, "overnight_files", lambda self, day: files if day == DAY else []
    )
    client = TestClient(app)
    trace = client.get(f"/api/analytics/overnight/{DAY}").json()
    assert trace["median_hr"] == 55
    assert trace["hrv"][0] == {"time": "23:00:00", "x": 0, "y": 40}
    assert trace["stages"][0] == {"time": START.isoformat(), "stage": "light"}
    assert "2 of 3" in trace["files"][1]["detail"]
    assert client.get("/api/analytics/overnight/2025-01-03").json()["issues"]
    assert client.get("/api/analytics/overnight/invalid").status_code == 422
