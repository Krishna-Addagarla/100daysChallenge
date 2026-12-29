"""
100-Day Challenge - progress models

Only progress is stored here. The curriculum itself is in challenge_content/.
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
    track: Mapped[str] = mapped_column(String(30), nullable=False)
    day: Mapped[int] = mapped_column(Integer, nullable=False)
    task_key: Mapped[str] = mapped_column(String(120), nullable=False)
    # The learner's own calendar date, so streaks are right in every time zone
    done_on: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class ChallengeDay(Base):
    """Notes, completion and revision schedule for one day of one track."""

    __tablename__ = "challenge_days"
    __table_args__ = (UniqueConstraint("user_id", "track", "day"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    track: Mapped[str] = mapped_column(String(30), nullable=False)
    day: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    completed_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    reviews_done: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    review_due: Mapped[date | None] = mapped_column(Date, nullable=True)
