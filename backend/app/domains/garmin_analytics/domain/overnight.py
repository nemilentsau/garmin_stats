"""Review one candidate window. Never pool files to resolve ambiguous nights."""

from datetime import date, datetime, timedelta
from statistics import mean, median

from app.domains.garmin_analytics.contracts.overnight import (
    OvernightTrace,
    StageMarker,
    TraceFile,
    TracePoint,
)
from app.domains.garmin_health.contracts import RunningActivitySession
from app.domains.garmin_health.contracts.overnight import OvernightFile


def _describe(file: OvernightFile, count: int) -> str:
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
    return (
        f"HRV readings in window · {count} of {len(file.samples)}"
        f" · {summaries or 'no summary'}"
    )


def _run_issue(run: RunningActivitySession, start: datetime, stop: datetime) -> str | None:
    # Only use the session date to scope incomplete records. A timed run can
    # start on an earlier date and still overlap sleep after midnight.
    on_sleep_date = start.date().isoformat() <= run.session_date <= stop.date().isoformat()
    try:
        began = datetime.fromisoformat(run.start_time_local).replace(tzinfo=None)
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
    if len(sleep) == 1:
        record = sleep[0]
        if len(record.starts) == len(record.stops) == 1 and (
            record.starts[0] < record.stops[0]
            and record.stops[0].date() == day
            and record.stops[0] - record.starts[0] <= timedelta(days=1)
        ):
            trace.start, trace.stop = record.starts[0], record.stops[0]
            trace.hours = (trace.stop - trace.start).total_seconds() / 3600
            trace.stages = [StageMarker(time=t, stage=s) for t, s in record.stages]
            if not record.stages or any(
                not trace.start <= t <= trace.stop for t, _ in record.stages
            ):
                trace.issues.append("Sleep stages are missing or outside the window.")
        else:
            trace.issues.append("No unique sleep interval ending on this date.")

    start, stop = trace.start, trace.stop
    offsets: set[float] = set()
    for file in files:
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
            if stop and any(t < stop for t, _ in file.summaries):
                trace.issues.append("The HRV summary precedes the end of recorded sleep.")
            if any(t.date() != day for t, _ in file.summaries):
                trace.issues.append("The HRV summary belongs to another local date.")
        offsets.update(file.offsets)
        trace.files.append(
            TraceFile(
                archive=file.archive,
                name=file.name,
                offsets=file.offsets,
                detail=_describe(file, len(points)),
            )
        )
        trace.issues.extend(file.issues)
    if len(offsets) > 1:
        trace.issues.append("Multiple UTC offsets make local times ambiguous.")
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
    return trace
