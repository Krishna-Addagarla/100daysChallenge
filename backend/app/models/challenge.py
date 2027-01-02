"""
100 Days Challenge - progress models

Only ticks and notes are stored. The curriculum itself is in challenge_content/.
"""

from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class ChallengeTick(Base):
    """One row per ticked item. Un-ticking deletes the row."""

    __tablename__ = "challenge_ticks"
    __table_args__ = (UniqueConstraint("user_id", "track", "day", "task_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    track: Mapped[str] = mapped_column(String(30), nullable=False)  # or "practice"
    day: Mapped[int] = mapped_column(Integer, nullable=False)
    task_key: Mapped[str] = mapped_column(String(120), nullable=False)
    # The learner's own calendar date, so streaks are right in every time zone
    done_on: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class ChallengeNote(Base):
    """The learner's own notes for one study day or practice day."""

    __tablename__ = "challenge_notes"
    __table_args__ = (UniqueConstraint("user_id", "kind", "number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    kind: Mapped[str] = mapped_column(String(10), nullable=False)  # day | practice
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, default="", nullable=False)


class OwnTopic(Base):
    """A topic that the learner added to a study day, a practice day or an own extra day."""

    __tablename__ = "own_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    kind: Mapped[str] = mapped_column(String(10), nullable=False)  # day | practice | extra
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    track: Mapped[str] = mapped_column(String(30), default="", nullable=False)  # empty: none of the three
    url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    done_on: Mapped[date | None] = mapped_column(Date, nullable=True)  # empty: still open


class ExtraDay(Base):
    """A day that the learner added. It is outside the 120 steps, so it never blocks them."""

    __tablename__ = "extra_days"
    __table_args__ = (UniqueConstraint("user_id", "number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
