"""File-level evidence for read-only sleep inspection, independent of day rollups."""

from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass
class OvernightFile:
    """Local, fixed-offset timestamps preserve the instant across clock changes."""

    archive: date
    name: str
    kind: str
    offsets: list[float] = field(default_factory=list)
    starts: list[datetime] = field(default_factory=list)
    stops: list[datetime] = field(default_factory=list)
    stages: list[tuple[datetime, str]] = field(default_factory=list)
    assessments: int = 0
    summaries: list[tuple[datetime, float | None]] = field(default_factory=list)
    samples: list[tuple[datetime, float]] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    # WELLNESS monitoring markers or the HRV file's own clock correlations.
    clock_markers: list[datetime] = field(default_factory=list)
    hrv_slots: list[datetime] = field(default_factory=list)
