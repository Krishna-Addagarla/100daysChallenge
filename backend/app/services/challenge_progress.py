"""
100-Day Challenge - progress rules

- A day is complete when every item on it is ticked.
- The next day unlocks only then. Any later day can be read, but not ticked.
- A completed day comes back for revision after 7 days, and again 30 days after that.
"""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
from itertools import accumulate

from fastapi import HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import ChallengeDay, ChallengeTick
from app.services.challenge_content import Day, Track, get_tracks

REVIEW_GAPS = (7, 30)
MINUTES_PER_REVIEW_QUESTION = 2
MAX_DAILY_MINUTES = 360


def review_minutes(day: Day) -> int:
    """Revising a day means answering its Prove questions from memory."""
    return MINUTES_PER_REVIEW_QUESTION * sum(task.kind == "prove" for task in day.tasks)


def planned_minutes(tracks: dict[str, Track], number: int) -> int:
    """Study plus revision on this calendar day, for a learner who finishes every day on time."""
    total = 0
    for track in tracks.values():
        total += track.day(number).minutes
        for gap in accumulate(REVIEW_GAPS):
            if number > gap:
                total += review_minutes(track.day(number - gap))
    return total


def find_track(slug: str) -> Track:
    track = get_tracks().get(slug)
    if track is None:
        raise HTTPException(404, "Unknown track")
    return track


def find_day(track: Track, number: int) -> Day:
    day = track.day(number)
    if day is None:
        raise HTTPException(404, "Unknown day")
    return day


def check_today(today: date) -> date:
    """Accept the browser's local date, but only if it is a plausible 'today'."""
    if abs((today - datetime.now(timezone.utc).date()).days) > 1:
        raise HTTPException(422, "Your computer's date looks wrong. Please check it.")
    return today


async def _insert_if_missing(db: AsyncSession, model, **values) -> None:
    """Insert that is safe when two requests arrive at the same moment."""
    dialect = postgresql if db.bind.dialect.name == "postgresql" else sqlite
    await db.execute(dialect.insert(model).values(**values).on_conflict_do_nothing())


async def get_day_row(db: AsyncSession, user_id: str, track: str, day: int) -> ChallengeDay:
    """Fetch the row for this day, creating it when needed, and lock it until the next commit."""
    await _insert_if_missing(
        db, ChallengeDay, user_id=user_id, track=track, day=day, notes="", reviews_done=0
    )
    result = await db.execute(
        select(ChallengeDay)
        .where(
            ChallengeDay.user_id == user_id,
            ChallengeDay.track == track,
            ChallengeDay.day == day,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return result.scalar_one()


async def load_days(db: AsyncSession, user_id: str) -> dict[str, dict[int, ChallengeDay]]:
    rows = (
        await db.execute(select(ChallengeDay).where(ChallengeDay.user_id == user_id))
    ).scalars()
    out: dict[str, dict[int, ChallengeDay]] = {slug: {} for slug in get_tracks()}
    for row in rows:
        out.setdefault(row.track, {})[row.day] = row
    return out


async def load_ticks(db: AsyncSession, user_id: str) -> dict[tuple[str, int], dict[str, date]]:
    rows = await db.execute(
        select(
            ChallengeTick.track, ChallengeTick.day, ChallengeTick.task_key, ChallengeTick.done_on
        ).where(ChallengeTick.user_id == user_id)
    )
    out: dict[tuple[str, int], dict[str, date]] = {}
    for track, day, key, done_on in rows:
        out.setdefault((track, day), {})[key] = done_on
    return out


def current_day(track: Track, rows: dict[int, ChallengeDay]) -> int | None:
    """The first unfinished day, or None when all are done."""
    for day in track.days:
        row = rows.get(day.number)
        if row is None or row.completed_on is None:
            return day.number
    return None


def day_status(number: int, current: int | None, row: ChallengeDay | None) -> str:
    if row is not None and row.completed_on is not None:
        return "done"
    return "current" if number == current else "locked"


def ticked_count(day: Day, ticks: dict[str, date]) -> int:
    return sum(task.key in ticks for task in day.tasks)


def _finish(row: ChallengeDay, on: date) -> None:
    row.completed_on = on
    row.reviews_done = 0
    row.review_due = on + timedelta(days=REVIEW_GAPS[0])


async def set_tick(
    db: AsyncSession, user_id: str, track: Track, day: Day, key: str, done: bool, today: date
) -> None:
    if key not in {task.key for task in day.tasks}:
        raise HTTPException(404, "Unknown item")

    rows = (await load_days(db, user_id))[track.slug]
    current = current_day(track, rows)
    if done and current is not None and day.number > current:
        raise HTTPException(409, f"Finish day {current} first. This day unlocks after it.")

    # The lock comes first, so ticks sent at the same moment are handled one after another
    row = await get_day_row(db, user_id, track.slug, day.number)
    if done:
        await _insert_if_missing(
            db,
            ChallengeTick,
            user_id=user_id,
            track=track.slug,
            day=day.number,
            task_key=key,
            done_on=today,
            created_at=datetime.now(timezone.utc),
        )
    else:
        await db.execute(
            delete(ChallengeTick).where(
                ChallengeTick.user_id == user_id,
                ChallengeTick.track == track.slug,
                ChallengeTick.day == day.number,
                ChallengeTick.task_key == key,
            )
        )

    keys = [task.key for task in day.tasks]
    count = await db.scalar(
        select(func.count())
        .select_from(ChallengeTick)
        .where(
            ChallengeTick.user_id == user_id,
            ChallengeTick.track == track.slug,
            ChallengeTick.day == day.number,
            ChallengeTick.task_key.in_(keys),
        )
    )
    if count == len(keys) and row.completed_on is None:
        _finish(row, today)
    # Only un-ticking reopens a day. Items added to the curriculum later do not.
    elif not done and count < len(keys) and row.completed_on is not None:
        row.completed_on = None
        row.reviews_done = 0
        row.review_due = None
    await db.commit()


async def finish_full_days(db: AsyncSession) -> int:
    """Finish days that are fully ticked but still open.

    This happens when the last open item is removed from the curriculum. Runs at startup.
    """
    rows = await db.execute(
        select(
            ChallengeTick.user_id,
            ChallengeTick.track,
            ChallengeTick.day,
            ChallengeTick.task_key,
            ChallengeTick.done_on,
        )
    )
    ticks: dict[tuple[str, str, int], dict[str, date]] = {}
    for user_id, slug, number, key, done_on in rows:
        ticks.setdefault((user_id, slug, number), {})[key] = done_on

    fixed = 0
    for (user_id, slug, number), dates in ticks.items():
        track = get_tracks().get(slug)
        day = track.day(number) if track else None
        if day is None or ticked_count(day, dates) < len(day.tasks):
            continue
        row = await get_day_row(db, user_id, slug, number)
        if row.completed_on is None:
            _finish(row, max(dates[task.key] for task in day.tasks))
            fixed += 1
    await db.commit()
    return fixed


async def finish_review(
    db: AsyncSession, user_id: str, track: Track, day: Day, today: date
) -> ChallengeDay:
    row = await get_day_row(db, user_id, track.slug, day.number)
    if row.completed_on is None or row.review_due is None or row.review_due > today:
        raise HTTPException(409, "This day is not due for revision")
    row.reviews_done += 1
    row.review_due = (
        today + timedelta(days=REVIEW_GAPS[row.reviews_done])
        if row.reviews_done < len(REVIEW_GAPS)
        else None
    )
    await db.commit()
    return row


def streaks(active: set[date], today: date) -> tuple[int, int]:
    """(current, longest). Today not being done yet does not break the streak."""
    longest = run = 0
    previous = None
    for d in sorted(active):
        run = run + 1 if previous is not None and d - previous == timedelta(days=1) else 1
        longest = max(longest, run)
        previous = d
    cursor = today if today in active else today - timedelta(days=1)
    current = 0
    while cursor in active:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest


async def build_overview(db: AsyncSession, user_id: str, today: date) -> dict:
    all_days = await load_days(db, user_id)
    all_ticks = await load_ticks(db, user_id)
    activity = Counter(d for ticks in all_ticks.values() for d in ticks.values())

    tracks, reviews = [], []
    for slug, track in get_tracks().items():
        rows = all_days[slug]
        current = current_day(track, rows)
        done_dates = [r.completed_on for r in rows.values() if r.completed_on]
        remaining = len(track.days) - len(done_dates)
        day = track.day(current) if current else None
        # One day of the plan per calendar day, counting today if it is still free
        finish = today + timedelta(days=remaining - (0 if today in done_dates else 1))
        tracks.append(
            {
                "slug": slug,
                "title": track.title,
                "tagline": track.tagline,
                "total_days": len(track.days),
                "days_done": len(done_dates),
                "done_days": sorted(n for n, r in rows.items() if r.completed_on),
                "finish_on": finish if remaining else None,
                "current": day
                and {
                    "day": day.number,
                    "title": day.title,
                    "goal": day.goal,
                    "minutes": day.minutes,
                    "phase": track.phases[day.phase].title,
                    "ticked": ticked_count(day, all_ticks.get((slug, day.number), {})),
                    "total": len(day.tasks),
                },
            }
        )
        for number, row in rows.items():
            if row.review_due and row.review_due <= today and track.day(number):
                reviews.append(
                    {
                        "track": slug,
                        "track_title": track.title,
                        "day": number,
                        "title": track.day(number).title,
                        "due": row.review_due,
                        "round": row.reviews_done + 1,
                        "minutes": review_minutes(track.day(number)),
                    }
                )

    current_streak, longest = streaks(set(activity), today)
    return {
        "tracks": tracks,
        "reviews": sorted(reviews, key=lambda r: (r["due"], r["day"])),
        "review_minutes": sum(r["minutes"] for r in reviews),
        "current_streak": current_streak,
        "longest_streak": longest,
        "ticked_today": activity.get(today, 0),
        "problems_solved": sum(
            key.startswith("lc:") for ticks in all_ticks.values() for key in ticks
        ),
    }
