"""
100 Days Challenge - the learner's own topics and extra days

They are extra: they count for the streak, and the practice day lists the open ones, but they never
block the next step. They can be ticked at any time.
"""

from dataclasses import dataclass, field
from datetime import date

from fastapi import HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import ChallengeNote, ExtraDay, OwnTopic
from app.services.challenge_plan import find_step

EXTRA = "extra"
MAX_TOPICS = 30  # on one day
MAX_DAYS = 100


@dataclass
class Own:
    """Everything that one learner added."""

    topics: list[OwnTopic] = field(default_factory=list)
    days: list[ExtraDay] = field(default_factory=list)

    def on(self, kind: str, number: int) -> list[OwnTopic]:
        return [t for t in self.topics if (t.kind, t.number) == (kind, number)]

    def open_days(self) -> int:
        """Extra days that still need a day in the calendar. A day without topics counts too."""
        topics = [self.on(EXTRA, d.number) for d in self.days]
        return sum(not own or any(t.done_on is None for t in own) for own in topics)


def to_dict(topic: OwnTopic) -> dict:
    return {
        "id": topic.id, "kind": topic.kind, "number": topic.number, "title": topic.title, "track": topic.track,
        "url": topic.url, "minutes": topic.minutes, "done": topic.done_on is not None,
    }


async def load_own(db: AsyncSession, user_id: str) -> Own:
    topics = await db.scalars(select(OwnTopic).where(OwnTopic.user_id == user_id).order_by(OwnTopic.id))
    days = await db.scalars(select(ExtraDay).where(ExtraDay.user_id == user_id).order_by(ExtraDay.number))
    return Own(list(topics), list(days))


async def find_topic(db: AsyncSession, user_id: str, topic_id: int) -> OwnTopic:
    # A larger number does not fit into the column, and PostgreSQL would fail
    topic = await db.get(OwnTopic, topic_id) if 0 < topic_id < 2**31 else None
    if topic is None or topic.user_id != user_id:
        raise HTTPException(404, "This topic is not there any more.")
    return topic


async def find_day(db: AsyncSession, user_id: str, number: int) -> ExtraDay:
    own = await load_own(db, user_id)
    day = next((d for d in own.days if d.number == number), None)
    if day is None:
        raise HTTPException(404, "This extra day is not there any more.")
    return day


async def save_topic(db: AsyncSession, user_id: str, values: dict, topic: OwnTopic | None = None) -> OwnTopic:
    """Add a topic, or change one. `kind` and `number` say on which day it is."""
    kind, number = values["kind"], values["number"]
    if kind == EXTRA:
        await find_day(db, user_id, number)
    elif find_step(kind, number) is None:
        raise HTTPException(404, "There is no such day.")
    moved = topic is None or (topic.kind, topic.number) != (kind, number)
    if moved and len((await load_own(db, user_id)).on(kind, number)) >= MAX_TOPICS:
        raise HTTPException(409, f"This day already has {MAX_TOPICS} topics of your own. Please choose another day.")
    if topic is None:
        topic = OwnTopic(user_id=user_id)
        db.add(topic)
    for name, value in values.items():
        setattr(topic, name, value)
    await db.commit()
    return topic


async def tick_topic(db: AsyncSession, topic: OwnTopic, done: bool, today: date) -> None:
    if done != (topic.done_on is not None):  # a second tick must not change the date of the first
        topic.done_on = today if done else None
        await db.commit()


async def add_day(db: AsyncSession, user_id: str, title: str) -> ExtraDay:
    for _ in range(5):
        count, last = (
            await db.execute(
                select(func.count(), func.max(ExtraDay.number)).where(ExtraDay.user_id == user_id)
            )
        ).one()
        if count >= MAX_DAYS:
            raise HTTPException(409, f"You already have {MAX_DAYS} extra days.")
        day = ExtraDay(user_id=user_id, number=(last or 0) + 1, title=title)
        db.add(day)
        try:
            await db.commit()
            return day
        except IntegrityError:  # another request took this number a moment ago
            await db.rollback()
    raise HTTPException(409, "The day was not added. Please try again.")


async def delete_day(db: AsyncSession, user_id: str, number: int) -> None:
    """Delete an extra day with its topics and notes."""
    await find_day(db, user_id, number)
    for table in (OwnTopic, ChallengeNote):
        await db.execute(
            delete(table).where(table.user_id == user_id, table.kind == EXTRA, table.number == number)
        )
    await db.execute(delete(ExtraDay).where(ExtraDay.user_id == user_id, ExtraDay.number == number))
    await db.commit()
