"""
100 Days Challenge - Models Package
Imports all models so database init can discover them.
"""

from app.models.challenge import ChallengeDay, ChallengeTick
from app.models.user import User

__all__ = ["User", "ChallengeDay", "ChallengeTick"]
