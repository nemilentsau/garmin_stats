"""SQLite-backed journal repository adapter.

This module is the persistence boundary for user-authored daily check-ins and
freeform notes. It owns journal-specific CRUD and recent-entry caching while
shared SQLite schema initialization remains with app bootstrap.
"""

from __future__ import annotations

from datetime import date, datetime

from app.domains.journal.contracts import (
    DailyCheckIn,
    MorningEntry,
    MorningRevision,
    Note,
)
from app.infra import cache, sqlite
from app.infra.jsonstore import JsonStore

_STORE = JsonStore({"daily_checkins", "notes"})


def save_daily_checkin(checkin: DailyCheckIn) -> None:
    """Persist one daily check-in and invalidate the full check-in cache."""
    _STORE.save(
        "daily_checkins",
        checkin.id,
        checkin.model_dump_json(),
        extra_columns={"entry_date": checkin.date},
    )
    cache.evict(cache.DAILY_CHECKINS)


def load_daily_checkins(
    date: str | None = None,
    *,
    last_n: int | None = None,
) -> list[DailyCheckIn]:
    """Load daily check-ins, optionally filtered by date or recent count."""
    if date is None and last_n is None:
        return cache.cached(cache.DAILY_CHECKINS, _fetch_all_daily_checkins)
    where_sql = "entry_date = ?" if date is not None else ""
    params = (date,) if date is not None else ()
    return _STORE.load_many(
        "daily_checkins",
        DailyCheckIn,
        where_sql=where_sql,
        params=params,
        order_by="entry_date, id",
        last_n=last_n,
    )


def _fetch_all_daily_checkins() -> list[DailyCheckIn]:
    return _STORE.load_many(
        "daily_checkins",
        DailyCheckIn,
        order_by="entry_date, id",
    )


def save_note(note: Note) -> None:
    """Persist one journal note."""
    _STORE.save(
        "notes",
        note.id,
        note.model_dump_json(),
        extra_columns={"entry_date": note.date},
    )


def load_notes(
    date: str | None = None,
    *,
    last_n: int | None = None,
) -> list[Note]:
    """Load journal notes, optionally filtered by date or recent count."""
    where_sql = "entry_date = ?" if date is not None else ""
    params = (date,) if date is not None else ()
    return _STORE.load_many(
        "notes",
        Note,
        where_sql=where_sql,
        params=params,
        order_by="entry_date, created_at, id",
        last_n=last_n,
    )


class SqliteJournalRepository:
    """Repository adapter wired by bootstrap for journal use cases.

    The adapter exposes the application dependency while keeping table names,
    cache invalidation, and JSON-store query details local to this module.
    """

    def list_checkins(
        self,
        *,
        date: str | None = None,
        last_n: int | None = None,
    ) -> list[DailyCheckIn]:
        return load_daily_checkins(date=date, last_n=last_n)

    def save_checkin(self, checkin: DailyCheckIn) -> None:
        save_daily_checkin(checkin)

    def list_notes(
        self,
        *,
        date: str | None = None,
        last_n: int | None = None,
    ) -> list[Note]:
        return load_notes(date=date, last_n=last_n)

    def save_note(self, note: Note) -> None:
        save_note(note)

    def morning_history(self, day: str) -> list[MorningRevision]:
        with sqlite.connect() as con:
            rows = con.execute(
                "SELECT * FROM morning_observations WHERE wake_date = ? ORDER BY revision DESC",
                (day,),
            )
            return [
                MorningRevision.model_validate(
                    {
                        "wake_date": day,
                        "revision": row["revision"],
                        "recorded_at": row["recorded_at"],
                        "entry": MorningEntry.model_validate_json(row["data"]),
                    }
                )
                for row in rows
            ]

    def append_morning(
        self, day: str, revision: int, entry: MorningEntry
    ) -> MorningRevision | None:
        """Check the base revision under the write lock so two tabs cannot clobber edits."""
        with sqlite.connect() as con, con:
            con.execute("BEGIN IMMEDIATE")
            current = con.execute(
                "SELECT coalesce(max(revision), 0) FROM morning_observations WHERE wake_date = ?",
                (day,),
            ).fetchone()[0]
            if revision != current:
                return None
            saved = MorningRevision(
                wake_date=date.fromisoformat(day),
                revision=revision + 1,
                recorded_at=datetime.now().astimezone(),
                entry=entry,
            )
            con.execute(
                "INSERT INTO morning_observations (wake_date, revision, recorded_at, data) "
                "VALUES (?, ?, ?, ?)",
                (day, saved.revision, saved.recorded_at.isoformat(), entry.model_dump_json()),
            )
            return saved
