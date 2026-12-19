"""Selected-night inspection. All timestamps are local wall times."""

from datetime import date, datetime

from app.contracts.base import DefaultsRequired


class TraceFile(DefaultsRequired):
    archive: date
    name: str
    offsets: list[float]
    detail: str


class TracePoint(DefaultsRequired):
    x: float  # hours from the start of the recording
    y: float
    time: str


class StageMarker(DefaultsRequired):
    time: datetime
    stage: str


class OvernightTrace(DefaultsRequired):
    day: date
    files: list[TraceFile]
    issues: list[str]
    start: datetime | None = None
    stop: datetime | None = None
    hours: float | None = None
    stages: list[StageMarker] = []
    heart_rate: list[TracePoint] = []
    hrv: list[TracePoint] = []
    median_hr: float | None = None
    average_hrv: float | None = None
    garmin_hrv: float | None = None
