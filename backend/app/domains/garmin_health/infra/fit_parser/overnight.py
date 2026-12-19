"""Inspect extracted files without changing canonical ingest or the database."""

from datetime import date, datetime, timedelta
from pathlib import Path

from app.domains.garmin_health.contracts.overnight import OvernightFile
from app.domains.garmin_health.infra.fit_parser.decode import decode_fit_file
from app.domains.garmin_health.infra.fit_parser.extractors import _extract_wellness
from app.domains.garmin_health.infra.fit_parser.files import _classify_fit_file_type
from app.domains.garmin_health.infra.fit_parser.timestamps import (
    Breakpoint,
    UtcOffsetTimeline,
    _extract_utc_offset_breakpoints,
    _shift_iso,
    parse_datetime,
)


def _read_messages(source: OvernightFile, messages: dict, timeline: UtcOffsetTimeline) -> None:
    def local(value: object) -> datetime:
        stamp = _shift_iso(parse_datetime(value), timeline)
        if not stamp:
            raise ValueError("Missing timestamp")
        return datetime.fromisoformat(stamp)

    if source.kind == "WELLNESS":
        readings = _extract_wellness(messages, source.archive.isoformat()).heart_rate
        source.samples = [(local(r.timestamp), r.value) for r in readings if r.timestamp]
        if len(source.samples) != len(readings):
            source.issues.append("Heart rate has unanchored timestamps.")
    elif source.kind == "SLEEP_DATA":
        # Event 74 brackets recorded sleep in the inspected files. Treat it as
        # a candidate window only. Stage timestamps alone cannot define onset.
        for event in messages.get("event_mesgs", []):
            if event.get("event") == 74:
                if event.get("event_type") == "start":
                    source.starts.append(local(event.get("timestamp")))
                elif event.get("event_type") == "stop":
                    source.stops.append(local(event.get("timestamp")))
        source.stages = [
            (local(m.get("timestamp")), str(m.get("sleep_level", "unknown")))
            for m in messages.get("sleep_level_mesgs", [])
        ]
        source.assessments = len(messages.get("sleep_assessment_mesgs", []))
    else:
        source.summaries = [
            (local(m.get("timestamp")), m.get("last_night_average"))
            for m in messages.get("hrv_status_summary_mesgs", [])
        ]
        source.samples = [
            (local(m.get("timestamp")), m["value"])
            for m in messages.get("hrv_value_mesgs", [])
            if m.get("value") is not None
        ]


def _read_day(root: Path, day: date) -> list[OvernightFile]:
    files: list[OvernightFile] = []
    markers: list[Breakpoint] = []
    decoded: list[tuple[OvernightFile, dict, list[Breakpoint]]] = []
    for path in sorted((root / day.isoformat()).rglob("*.fit")):
        kind = _classify_fit_file_type(path)
        if kind not in {"WELLNESS", "HRV_STATUS", "SLEEP_DATA"}:
            continue
        source = OvernightFile(day, path.name, kind)
        files.append(source)
        try:
            messages = decode_fit_file(path)
            own = _extract_utc_offset_breakpoints(messages) if kind == "WELLNESS" else []
        except Exception:
            source.issues.append("FIT decode failed.")
            continue
        markers.extend(own)
        decoded.append((source, messages, own))
    for source, messages, own in decoded:
        points = own or markers
        source.offsets = sorted({offset for _, offset in points})
        if not points:
            source.issues.append("No local offset markers.")
            continue
        try:
            _read_messages(source, messages, UtcOffsetTimeline(points))
        except ValueError, TypeError, OverflowError:
            source.issues.append("Incomplete or invalid readings.")
    return files


def read_overnight_files(root: Path, day: date) -> list[OvernightFile]:
    """Adjacent archives may contain pre-midnight HR or another sleep ending today."""
    return [
        file
        for delta in (-1, 0, 1)
        if 1 <= day.toordinal() + delta <= date.max.toordinal()
        for file in _read_day(root, day + timedelta(days=delta))
    ]
