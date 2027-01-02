"""
100 Days Challenge - progress rules

- The path has 120 steps: 5 study days, then 1 practice day, and so on.
- The next step opens when every "must do" task of this step is ticked.
- Other open tasks can be ticked later. The practice day lists them.
- Later steps can be read, but not ticked.
"""

from collections import Counter
from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import ChallengeNote, ChallengeTick
from app.services.challenge_content import Track, get_tracks
from app.services.challenge_plan import PRACTICE, Step, days_of_week, find_step, get_plan
from app.services.own_topics import Own

Ticks = dict[tuple[str, int], dict[str, date]]  # (track, day) -> item -> when


def find_track(slug: str) -> Track:
    track = get_tracks().get(slug)
    if track is None:
        raise HTTPException(404, "There is no such track.")
    return track


def get_step(kind: str, number: int) -> Step:
    step = find_step(kind, number)
    if step is None:
        raise HTTPException(404, "There is no such day. Study days go from 1 to 100, practice days from 1 to 20.")
    return step


def check_today(today: date) -> date:
    """Accept the browser's local date, but only if it is a plausible 'today'."""
    if abs((today - datetime.now(timezone.utc).date()).days) > 1:
        raise HTTPException(422, "Your computer's date looks wrong. Please check it.")
    return today


async def load_ticks(db: AsyncSession, user_id: str) -> Ticks:
    rows = await db.execute(
        select(
            ChallengeTick.track, ChallengeTick.day, ChallengeTick.task_key, ChallengeTick.done_on
        ).where(ChallengeTick.user_id == user_id)
    )
    out: Ticks = {}
    for track, day, key, done_on in rows:
        out.setdefault((track, day), {})[key] = done_on
    return out


def open_tasks(step: Step, ticks: Ticks, track: str | None = None) -> list[tuple[str, object]]:
    """The tasks of this step that are not ticked, with their track."""
    return [
        (slug, task)
        for slug, tasks in step.tasks.items()
        if track in (None, slug)
        for task in tasks
        if task.key not in ticks.get((slug, step.number), {})
    ]


def is_passed(step: Step, ticks: Ticks, track: str | None = None) -> bool:
    return not any(task.must for _, task in open_tasks(step, ticks, track))


def current_step(ticks: Ticks) -> Step | None:
    """The first step with an open "must do" task, or None at the end of the path."""
    return next((s for s in get_plan()[1] if not is_passed(s, ticks)), None)


def status(step: Step, ticks: Ticks, current: Step | None) -> str:
    if is_passed(step, ticks):
        return "done"
    return "current" if step is current else "locked"


async def set_tick(
    db: AsyncSession, user_id: str, step: Step, track: str, key: str, done: bool, today: date
) -> None:
    if key not in {task.key for task in step.tasks.get(track, [])}:
        raise HTTPException(404, "This task is not there any more. Please load the page again.")
    if done:
        current = current_step(await load_ticks(db, user_id))
        if current and step.index > current.index:
            name = f"{'practice day' if current.kind == PRACTICE else 'day'} {current.number}"
            raise HTTPException(409, f"First finish the must-do tasks of {name}.")
        # Safe when two requests arrive at the same moment
        dialect = postgresql if db.bind.dialect.name == "postgresql" else sqlite
        await db.execute(
            dialect.insert(ChallengeTick)
            .values(
                user_id=user_id, track=track, day=step.number, task_key=key,
                done_on=today, created_at=datetime.now(timezone.utc),
            )
            .on_conflict_do_nothing()
        )
    else:
        await db.execute(
            delete(ChallengeTick).where(
                ChallengeTick.user_id == user_id,
                ChallengeTick.track == track,
                ChallengeTick.day == step.number,
                ChallengeTick.task_key == key,
            )
        )
    await db.commit()


async def save_note(db: AsyncSession, user_id: str, kind: str, number: int, text: str) -> None:
    dialect = postgresql if db.bind.dialect.name == "postgresql" else sqlite
    await db.execute(
        dialect.insert(ChallengeNote)
        .values(user_id=user_id, kind=kind, number=number, text=text)
        .on_conflict_do_update(index_elements=["user_id", "kind", "number"], set_={"text": text})
    )
    await db.commit()


async def load_notes(db: AsyncSession, user_id: str, kind: str) -> dict[int, str]:
    """The notes of all days of this kind: number -> text."""
    rows = await db.execute(
        select(ChallengeNote.number, ChallengeNote.text).where(
            ChallengeNote.user_id == user_id, ChallengeNote.kind == kind
        )
    )
    return dict(rows.tuples().all())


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


def progress_of(step: Step, ticks: Ticks, today: date, own: Own) -> dict:
    """Everything on the page of a step that changes when something is ticked."""
    _, steps = get_plan()
    current = current_step(ticks)
    passed = [s for s in steps if is_passed(s, ticks)]
    activity = Counter(d for items in ticks.values() for d in items.values())
    activity.update(t.done_on for t in own.topics if t.done_on)
    streak, longest = streaks(set(activity), today)
    left = []
    if step.kind == PRACTICE:
        for number in days_of_week(step.number):
            day = get_step("day", number)
            left += [{"track": slug, "day": number, "title": t.title} for slug, t in open_tasks(day, ticks)]
            left += [
                {"track": "own", "day": number, "title": t.title} for t in own.on("day", number) if not t.done_on
            ]
    return {
        "ticked": {slug: list(ticks.get((slug, step.number), {})) for slug in step.tasks},
        "status": status(step, ticks, current),
        "current": current and {"kind": current.kind, "number": current.number},
        "week_steps": [
            {"kind": s.kind, "number": s.number, "status": status(s, ticks, current)}
            for s in steps
            if s.week == step.week
        ],
        "left_over": left,
        "steps_done": len(passed),
        "finish_on": today + timedelta(days=max(0, len(steps) - len(passed) + own.open_days() - 1)),
        "streak": streak,
        "longest_streak": longest,
        "ticked_today": activity.get(today, 0),
        "own_done": sum(t.done_on is not None for t in own.topics),
        "own_total": len(own.topics),
        "problems_solved": sum(key.startswith("lc:") for items in ticks.values() for key in items),
    }
