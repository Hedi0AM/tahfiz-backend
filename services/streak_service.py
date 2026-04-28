"""
Tahfiz AI — Streak Service

Manages the user's workout streak — the number of consecutive days
they have been active.  This is a key psychological retention tool.

Logic:
  - If the user worked out TODAY already → do nothing.
  - If the user worked out YESTERDAY → increment the streak by 1.
  - If 2+ days have passed → reset the streak to 1 (streak broken).
  - If no previous activity → start at 1.
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import models


def update_streak(user: models.User, db: Session):
    """
    Update the user's streak after they complete an exercise.

    What goes in:
        user — the User model object (we read/write streak fields).
        db   — the database session (used to commit changes).

    What comes out:
        Nothing (modifies the user object in place; caller commits).
    """
    now = datetime.now()
    today = now.date()  # Just the date part, without hours/minutes

    if user.last_activity_date:
        last_date = user.last_activity_date.date()

        if last_date == today:
            # Already worked out today — streak unchanged
            return

        elif last_date == today - timedelta(days=1):
            # Worked out yesterday → consecutive day → streak + 1
            user.streak += 1
        else:
            # Missed a day (or more) → streak resets to 1
            user.streak = 1
    else:
        # Very first workout ever → start the streak at 1
        user.streak = 1

    # Update the timestamp and lifetime counter
    user.last_activity_date = now
    user.total_workouts += 1


def calculate_streak(user: models.User) -> dict:
    """
    Read-only helper: return streak info without modifying anything.

    What goes in:  user — the User model object.
    What comes out: dict with 'streak', 'last_activity', 'total_workouts'.
    """
    return {
        "streak": user.streak,
        "last_activity": user.last_activity_date.isoformat() if user.last_activity_date else None,
        "total_workouts": user.total_workouts,
    }
