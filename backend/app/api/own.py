"""
100 Days Challenge - API routes for the learner's own topics and extra days
"""

from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import AfterValidator, BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.challenge import ExtraDay
from app.models.user import User
from app.schemas.text import Line, Typed
from app.services import challenge_progress as progress
from app.services import own_topics as own

router = APIRouter(prefix="/challenge", tags=["Own topics"])


def web_address(text: str) -> str:
    """Accept "example.com/page" too. Only web pages: a link must never run a script."""
    text = text.strip()
    if text and "://" not in text:
        text = f"https://{text}"
    if text and (not text.lower().startswith(("http://", "https://")) or " " in text or "." not in text):
        raise ValueError("not a web address")
    return text


class TopicRequest(BaseModel):
    kind: Literal["day", "practice", "extra"]
    number: int
    title: Line = Field(max_length=200)
    track: Literal["", "agentic-ai", "dsa", "system-design"] = ""
    url: Annotated[Typed, AfterValidator(web_address)] = Field(default="", max_length=490)
    minutes: int = Field(default=30, ge=5, le=360)


class DoneRequest(BaseModel):
    done: bool
    today: date


class DayRequest(BaseModel):
    title: Line = Field(max_length=120)


class NotesRequest(BaseModel):
    notes: Typed = Field(max_length=20_000)


def _day(day: ExtraDay, topics: list, notes: str = "") -> dict:
    return {"number": day.number, "title": day.title, "notes": notes, "topics": [own.to_dict(t) for t in topics]}


@router.post("/topics", status_code=201)
async def add_topic(
    body: TopicRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return own.to_dict(await own.save_topic(db, user.id, body.model_dump()))


@router.put("/topics/{topic_id}")
async def change_topic(
    topic_id: int, body: TopicRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    topic = await own.find_topic(db, user.id, topic_id)
    return own.to_dict(await own.save_topic(db, user.id, body.model_dump(), topic))


@router.put("/topics/{topic_id}/done")
async def tick_topic(
    topic_id: int, body: DoneRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    topic = await own.find_topic(db, user.id, topic_id)
    await own.tick_topic(db, topic, body.done, progress.check_today(body.today))
    return own.to_dict(topic)


@router.delete("/topics/{topic_id}")
async def delete_topic(
    topic_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    await db.delete(await own.find_topic(db, user.id, topic_id))
    await db.commit()
    return {"deleted": True}


@router.get("/extra")
async def extra_days(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    mine = await own.load_own(db, user.id)
    notes = await progress.load_notes(db, user.id, own.EXTRA)
    return [_day(d, mine.on(own.EXTRA, d.number), notes.get(d.number, "")) for d in mine.days]


@router.post("/extra", status_code=201)
async def add_extra_day(
    body: DayRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return _day(await own.add_day(db, user.id, body.title), [])


@router.put("/extra/{number}")
async def rename_extra_day(
    number: int, body: DayRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    day = await own.find_day(db, user.id, number)
    day.title = body.title
    await db.commit()
    return {"number": number, "title": day.title}


@router.put("/extra/{number}/notes")
async def save_extra_notes(
    number: int, body: NotesRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    await own.find_day(db, user.id, number)
    await progress.save_note(db, user.id, own.EXTRA, number, body.notes)
    return {"saved": True}


@router.delete("/extra/{number}")
async def delete_extra_day(
    number: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    await own.delete_day(db, user.id, number)
    return {"deleted": True}
