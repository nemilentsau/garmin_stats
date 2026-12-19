"""Review one candidate window. Never pool files to resolve ambiguous nights."""

from datetime import date, datetime, timedelta, timezone
from itertools import pairwise
from statistics import mean, median

from app.domains.garmin_analytics.contracts.overnight import (
    OvernightTrace,
    StageMarker,
    TraceFile,
    TracePoint,
)
from app.domains.garmin_health.contracts import RunningActivitySession
from app.domains.garmin_health.contracts.overnight import OvernightFile


def _describe(file: OvernightFile, count: int, slots: int) -> str:
    if file.issues:
        return " ".join(file.issues)
    if file.kind == "WELLNESS":
        return f"HR readings in window · {count} of {len(file.samples)}"
    if file.kind == "SLEEP_DATA":
        return f"Stage markers · {len(file.stages)}   /   Assessments · {file.assessments}"
    summaries = ", ".join(
        f"{value if value is not None else '—'} ms at {stamp:%H:%M:%S}"
        for stamp, value in file.summaries
    )
    coverage = f"{count} of {len(file.samples)}"
    if slots:
        coverage = f"{count} of {slots} timestamped slots"
    clocks = " → ".join(t.strftime("%z") for t in file.clock_markers)
    detail = f"HRV readings in window · {coverage} · {summaries or 'no summary'}"
    return f"{detail} · HRV offsets {clocks}" if clocks else detail


def _gap_minutes(points: list[TracePoint], hours: float) -> float:
    """Include both unobserved edges of the recording in the longest gap."""
    times = [0.0, *(p.x for p in points), hours]
    return round(max(b - a for a, b in pairwise(times)) * 60, 1)


def _clock_issue(
    files: list[OvernightFile], hrv: OvernightFile, start: datetime, stop: datetime
) -> str | None:
    """A change outside sleep is harmless only with independent clock evidence."""
    markers = hrv.clock_markers
    offset = start.utcoffset()
    # Offsets the wellness clock showed before, during and after the recording.
    before, during, after = {offset}, set[timedelta | None](), {offset}
    for file in files:
        if file.kind == "WELLNESS":
            for t in (*file.clock_markers, *(t for t, _ in file.samples)):
                (before if t < start else during if t < stop else after).add(t.utcoffset())
    if markers:
        # FIT event and slot times have second resolution. A final marker one
        # second late corroborates the clock, but its value stays out of the plot.
        # The instants must match. A marker's offset is a looser label: the first
        # can lag a change made before sleep and the final one is stamped when
        # the file closes. Accept another offset only where wellness showed it.
        if (
            len(markers) != 2
            or markers[0] != start
            or not hrv.hrv_slots
            or markers[-1] != max(hrv.hrv_slots)
            or markers[-1] < start
            or markers[-1] - stop > timedelta(seconds=1)
            or markers[0].utcoffset() not in before
            or markers[-1].utcoffset() not in after
        ):
            return "HRV clock markers disagree with the sleep recording."
    elif len({o for f in files for o in f.offsets}) > 1:
        return "Multiple UTC offsets without independent HRV clock markers."

    own = (*hrv.hrv_slots, *(t for t, _ in hrv.samples))
    if (
        stop.utcoffset() != offset
        or during - {offset}
        or any(t.utcoffset() != offset for t in own if start <= t < stop)
    ):
        return "Multiple UTC offsets during the sleep recording."
    return None


def _run_issue(run: RunningActivitySession, start: datetime, stop: datetime) -> str | None:
    # Only use the session date to scope incomplete records. A timed run can
    # start on an earlier date and still overlap sleep after midnight.
    on_sleep_date = start.date().isoformat() <= run.session_date <= stop.date().isoformat()
    try:
        began = datetime.fromisoformat(run.start_time_local)
        if began.tzinfo is None:
            zone = (
                timezone(timedelta(hours=run.utc_offset_hours))
                if run.utc_offset_hours is not None
                else start.tzinfo
            )
            began = began.replace(tzinfo=zone)
    except ValueError:
        return "A run has uncertain timing." if on_sleep_date else None
    if began >= stop:
        return None
    if run.elapsed_time_s is None:
        return "A run has uncertain duration." if on_sleep_date else None
    if began + timedelta(seconds=run.elapsed_time_s) > start:
        return "A recorded run overlaps the sleep window."
    return None


def inspect_night(
    day: date, files: list[OvernightFile], runs: list[RunningActivitySession]
) -> OvernightTrace:
    trace = OvernightTrace(day=day, files=[], issues=[])
    overnight = [
        f
        for f in files
        if f.kind != "WELLNESS"
        and (
            f.archive == day
            or any(t.date() == day for t in f.stops)
            or any(t.date() == day for t, _ in f.summaries)
        )
    ]
    sleep = [f for f in overnight if f.kind == "SLEEP_DATA"]
    hrv = [f for f in overnight if f.kind == "HRV_STATUS"]
    if not overnight:
        trace.issues.append("No overnight files for this date.")
    elif len(sleep) != 1 or sum(f.assessments for f in sleep) != 1:
        trace.issues.append("Expected one sleep file with one assessment.")
    if overnight and (len(hrv) != 1 or sum(len(f.summaries) for f in hrv) != 1):
        trace.issues.append("Expected one HRV file with one summary.")
    start = stop = None
    if len(sleep) == 1:
        record = sleep[0]
        if len(record.starts) == len(record.stops) == 1 and (
            record.starts[0] < record.stops[0]
            and record.stops[0].date() == day
            and record.stops[0] - record.starts[0] <= timedelta(days=1)
        ):
            start, stop = record.starts[0], record.stops[0]
            # Keep offsets through all comparisons. Only the public trace uses wall time.
            trace.start = start.replace(tzinfo=None)
            trace.stop = stop.replace(tzinfo=None)
            trace.hours = (stop - start).total_seconds() / 3600
            trace.stages = [
                StageMarker(time=t.replace(tzinfo=None), stage=s) for t, s in record.stages
            ]
            if not record.stages or any(not start <= t <= stop for t, _ in record.stages):
                trace.issues.append("Sleep stages are missing or outside the window.")
        else:
            trace.issues.append("No unique sleep interval ending on this date.")

    if start and stop and len(hrv) == 1 and (reason := _clock_issue(files, hrv[0], start, stop)):
        trace.issues.append(reason)
    sleep_source = None
    for file in files:
        slots = [t for t in file.hrv_slots if start and stop and start <= t < stop]
        points = [
            TracePoint(x=(t - start).total_seconds() / 3600, y=value, time=f"{t:%H:%M:%S}")
            for t, value in file.samples
            if start and stop and start <= t < stop
        ]
        if file.kind == "WELLNESS":
            if not points and not file.issues and file.archive != day:
                continue
            trace.heart_rate.extend(points)
        elif file not in overnight:
            continue
        elif file.kind == "HRV_STATUS":
            trace.hrv.extend(points)
            if len(slots) != len(set(slots)):
                trace.issues.append("Duplicate HRV timestamps.")
            if stop and any(t < stop for t, _ in file.summaries):
                trace.issues.append("The HRV summary precedes the end of recorded sleep.")
            if any(t.date() != day for t, _ in file.summaries):
                trace.issues.append("The HRV summary belongs to another local date.")
        source = TraceFile(
            archive=file.archive,
            name=file.name,
            offsets=file.offsets,
            detail=_describe(file, len(points), len(slots)),
        )
        trace.files.append(source)
        if file.kind == "SLEEP_DATA":
            sleep_source = source
        trace.issues.extend(file.issues)
    if start and stop:
        for run in runs:
            if reason := _run_issue(run, start, stop):
                trace.issues.append(reason)
        for name, series in [("HRV", trace.hrv), ("heart rate", trace.heart_rate)]:
            series.sort(key=lambda point: point.x)
            if not series:
                trace.issues.append(f"No {name} readings in the sleep window.")
            elif len({p.x for p in series}) != len(series):
                trace.issues.append(f"Duplicate {name} timestamps.")
    trace.issues = list(dict.fromkeys(trace.issues))
    if trace.issues:
        trace.heart_rate, trace.hrv = [], []
    else:
        trace.median_hr = median(p.y for p in trace.heart_rate)
        trace.average_hrv = round(mean(p.y for p in trace.hrv), 1)
        trace.garmin_hrv = hrv[0].summaries[0][1]
        if trace.hours and sleep_source:
            sleep_source.detail += (
                f" · Longest gaps including edges · HR "
                f"{_gap_minutes(trace.heart_rate, trace.hours):g} min"
                f" · HRV {_gap_minutes(trace.hrv, trace.hours):g} min"
            )
    return trace
