"""Pydantic contracts owned by the journal domain.

These models describe user-authored daily context: subjective check-ins and
freeform dated notes. Consumers may read them as context, but this domain owns
their request and response shapes.
"""

from __future__ import annotations

from datetime import date
from typing import Self

from pydantic import AwareDatetime, Field, NaiveDatetime, model_validator

from app.contracts.base import AutoTotalResponse, DefaultsRequired, StrictDefaultsRequired


class DailyCheckIn(DefaultsRequired):
    """Subjective daily state captured once per local date."""

    id: str
    date: str
    energy: int | None = None
    mood: int | None = None
    motivation: int | None = None
    soreness: int | None = None
    stress_subjective: int | None = None
    sleep_quality_subjective: int | None = None
    workload_subjective: int | None = None
    illness_flag: bool = False
    travel_flag: bool = False
    alcohol_flag: bool = False
    notes: str | None = None


class Note(DefaultsRequired):
    """Freeform user note attached to a local date."""

    id: str
    date: str
    category: str
    title: str
    content: str
    tags: list[str] = []


class DailyCheckInsResponse(AutoTotalResponse, items_field="checkins"):
    """List response for dated daily check-ins."""

    checkins: list[DailyCheckIn] = []


class NotesResponse(AutoTotalResponse, items_field="notes"):
    """List response for dated journal notes."""

    notes: list[Note] = []


class MorningEntry(StrictDefaultsRequired):
    """One full observation. Unanswered prompts remain unknown."""

    fatigue: int | None = Field(default=None, ge=1, le=5, strict=True)
    soreness: int | None = Field(default=None, ge=1, le=5, strict=True)
    drinks: float | None = Field(default=None, ge=0, allow_inf_nan=False, strict=True)
    last_drink_local: NaiveDatetime | None = None
    illness: bool | None = None
    injury: bool | None = None
    travel_or_altitude: bool | None = None
    unusual_stress: bool | None = None
    note: str | None = None

    @model_validator(mode="after")
    def consistent_drink_time(self) -> Self:
        if self.last_drink_local and not self.drinks:
            raise ValueError("A last drink time needs a positive drink count.")
        return self


class MorningEdit(StrictDefaultsRequired):
    expected_revision: int = Field(ge=0)
    entry: MorningEntry


class MorningRevision(StrictDefaultsRequired):
    wake_date: date
    revision: int
    recorded_at: AwareDatetime
    entry: MorningEntry
