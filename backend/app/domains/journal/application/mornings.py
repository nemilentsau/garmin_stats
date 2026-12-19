"""Morning observations belong to the local wake date, even on a later edit."""

from datetime import date, timedelta

from app.domains.journal.contracts import MorningEdit, MorningRevision
from app.domains.journal.dependencies import MorningRepository


def record_morning(repo: MorningRepository, day: date, edit: MorningEdit) -> MorningRevision | None:
    if day > date.today():
        raise ValueError("Choose today or an earlier wake date.")
    last = edit.entry.last_drink_local
    if last and not timedelta() <= day - last.date() <= timedelta(days=1):
        raise ValueError("Use the wake date or the previous date for the last drink.")
    if not edit.expected_revision and not any(
        value is not None and (not isinstance(value, str) or value.strip())
        for value in edit.entry.model_dump().values()
    ):
        raise ValueError("Answer at least one question or add a note.")
    return repo.append_morning(day.isoformat(), edit.expected_revision, edit.entry)
