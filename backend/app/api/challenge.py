"""
100-Day Challenge - API routes
"""

from datetime import date

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.services import challenge_progress as progress
from app.services.challenge_content import Day, Track, day_to_dict

router = APIRouter(prefix="/challenge", tags=["100-Day Challenge"])


class TickRequest(BaseModel):
    key: str = Field(max_length=120)
    done: bool
    today: date


class NotesRequest(BaseModel):
    notes: str = Field(max_length=20_000)


class ReviewRequest(BaseModel):
    today: date


async def _day_response(db: AsyncSession, user: User, track: Track, day: Day) -> dict:
    rows = (await progress.load_days(db, user.id))[track.slug]
    ticks = (await progress.load_ticks(db, user.id)).get((track.slug, day.number), {})
    current = progress.current_day(track, rows)
    row = rows.get(day.number)
    data = day_to_dict(day)
    for task in data["tasks"]:
        task["done"] = task["key"] in ticks
    phase = track.phases[day.phase]
    return data | {
        "track": track.slug,
        "track_title": track.title,
        "total_days": len(track.days),
        "phase_title": phase.title,
        "status": progress.day_status(day.number, current, row),
        "current_day": current,
        "notes": row.notes if row else "",
        "completed_on": row.completed_on if row else None,
        "review_due": row.review_due if row else None,
        "reviews_done": row.reviews_done if row else 0,
    }


@router.get("/overview")
async def overview(
    today: date = Query(),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Everything the Today page needs."""
    return await progress.build_overview(db, user.id, progress.check_today(today))


@router.get("/{track}")
async def track_plan(
    track: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """The full 100-day plan of one track, with the status of every day."""
    found = progress.find_track(track)
    rows = (await progress.load_days(db, user.id))[track]
    ticks = await progress.load_ticks(db, user.id)
    current = progress.current_day(found, rows)
    return {
        "slug": found.slug,
        "title": found.title,
        "tagline": found.tagline,
        "current_day": current,
        "phases": [
            {
                "title": phase.title,
                "outcome": phase.outcome,
                "start": phase.start,
                "end": phase.end,
                "days": [
                    {
                        "number": d.number,
                        "title": d.title,
                        "minutes": d.minutes,
                        "status": progress.day_status(d.number, current, rows.get(d.number)),
                        "ticked": progress.ticked_count(d, ticks.get((track, d.number), {})),
                        "total": len(d.tasks),
                    }
                    for d in found.days
                    if d.phase == index
                ],
            }
            for index, phase in enumerate(found.phases)
        ],
    }


@router.get("/{track}/days/{number}")
async def day_detail(
    track: str,
    number: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    found = progress.find_track(track)
    return await _day_response(db, user, found, progress.find_day(found, number))


@router.put("/{track}/days/{number}/tasks")
async def tick_task(
    track: str,
    number: int,
    body: TickRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Tick or un-tick one item. Finishing the last item unlocks the next day."""
    found = progress.find_track(track)
    day = progress.find_day(found, number)
    today = progress.check_today(body.today)
    await progress.set_tick(db, user.id, found, day, body.key, body.done, today)
    return await _day_response(db, user, found, day)


@router.put("/{track}/days/{number}/notes")
async def save_notes(
    track: str,
    number: int,
    body: NotesRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    found = progress.find_track(track)
    progress.find_day(found, number)
    row = await progress.get_day_row(db, user.id, track, number)
    row.notes = body.notes
    await db.commit()
    return {"saved": True}


@router.post("/{track}/days/{number}/review")
async def review_day(
    track: str,
    number: int,
    body: ReviewRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark a due revision as done and schedule the next one."""
    found = progress.find_track(track)
    day = progress.find_day(found, number)
    await progress.finish_review(db, user.id, found, day, progress.check_today(body.today))
    return await _day_response(db, user, found, day)
