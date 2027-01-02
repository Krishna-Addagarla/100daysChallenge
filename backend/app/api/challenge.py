"""
100 Days Challenge - API routes
"""

from dataclasses import asdict
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.text import Typed
from app.services import challenge_progress as progress
from app.services.challenge_content import get_tracks
from app.services.challenge_plan import PRACTICE, Step, get_plan
from app.services.own_topics import load_own, to_dict

router = APIRouter(prefix="/challenge", tags=["100 Days Challenge"])
Kind = Literal["day", "practice"]


class TickRequest(BaseModel):
    track: str = Field(max_length=30)
    key: str = Field(max_length=120)
    done: bool
    today: date


class NotesRequest(BaseModel):
    notes: Typed = Field(max_length=20_000)


def _sections(step: Step) -> list[dict]:
    """One block of the to-do list per track, or a single block on a practice day."""
    if step.kind == PRACTICE:
        tasks = [asdict(t) for t in step.tasks[PRACTICE]]
        return [{"track": PRACTICE, "title": "Practice", "minutes": step.minutes, "tasks": tasks}]
    return [
        {"track": slug, "title": track.title, "phase": track.phases[day.phase].title, "day_title": day.title}
        | {k: v for k, v in asdict(day).items() if k not in ("number", "title", "phase")}
        for slug, track in get_tracks().items()
        for day in [track.day(step.number)]
    ]


async def _step_response(db: AsyncSession, user: User, step: Step, today: date) -> dict:
    weeks, steps = get_plan()
    week = weeks[step.week - 1]
    own = await load_own(db, user.id)
    return {
        "kind": step.kind,
        "number": step.number,
        "index": step.index,
        "total": len(steps),
        "week": week.number,
        "week_title": week.title,
        "aim": week.aim,
        "note": step.note,
        "minutes": step.minutes,
        "sections": _sections(step),
        "own": [to_dict(t) for t in own.on(step.kind, step.number)],
        "notes": (await progress.load_notes(db, user.id, step.kind)).get(step.number, ""),
        "progress": progress.progress_of(step, await progress.load_ticks(db, user.id), today, own),
    }


@router.get("/today")
async def today_step(
    today: date = Query(), user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """The step to work on now. After the last one, the last one again."""
    today = progress.check_today(today)
    step = progress.current_step(await progress.load_ticks(db, user.id)) or get_plan()[1][-1]
    return await _step_response(db, user, step, today)


@router.get("/tracks/{slug}")
async def track_plan(
    slug: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """The roadmap of one track, with the status of every study day."""
    track = progress.find_track(slug)
    ticks = await progress.load_ticks(db, user.id)
    current = progress.current_step(ticks)
    # On a practice day the next study day is the one to show
    now = current and (current.number if current.kind == "day" else current.number * 5 + 1)
    days = []
    for d in track.days:
        step = progress.get_step("day", d.number)
        passed = progress.is_passed(step, ticks, slug)
        state = "done" if passed else "current" if d.number == now else "locked"
        days.append({
            "number": d.number, "title": d.title, "minutes": d.minutes, "status": state,
            "ticked": len(d.tasks) - len(progress.open_tasks(step, ticks, slug)), "total": len(d.tasks),
        })
    return {
        "slug": slug,
        "title": track.title,
        "tagline": track.tagline,
        "videos": track.videos,
        "phases": [
            {
                "title": phase.title,
                "outcome": phase.outcome,
                "start": phase.start,
                "end": phase.end,
                "roadmap": phase.roadmap,
                "days": days[phase.start - 1 : phase.end],
            }
            for phase in track.phases
        ],
    }


@router.get("/steps/{kind}/{number}")
async def step_detail(
    kind: Kind,
    number: int,
    today: date = Query(),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await _step_response(db, user, progress.get_step(kind, number), progress.check_today(today))


@router.put("/steps/{kind}/{number}/ticks")
async def tick_task(
    kind: Kind,
    number: int,
    body: TickRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Tick or un-tick one task. Returns only what changed: the progress of this step."""
    step = progress.get_step(kind, number)
    today = progress.check_today(body.today)
    await progress.set_tick(db, user.id, step, body.track, body.key, body.done, today)
    return progress.progress_of(step, await progress.load_ticks(db, user.id), today, await load_own(db, user.id))


@router.put("/steps/{kind}/{number}/notes")
async def save_notes(
    kind: Kind,
    number: int,
    body: NotesRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    progress.get_step(kind, number)
    await progress.save_note(db, user.id, kind, number, body.notes)
    return {"saved": True}
