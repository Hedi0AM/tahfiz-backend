"""
Tahfiz AI — Users Router

Manages the user's personal profile, streak data, and GPS location.

Routes:
  - POST /user/profile   → save/update onboarding data (weight, height, goal)
  - GET  /user/profile    → retrieve the user's profile
  - GET  /user/streak     → get current streak info
  - POST /user/location   → update GPS coordinates for geo-motivation
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import models, schemas
from database import get_db
from routers.auth import get_current_user             # Identifies who is calling
from services.streak_service import calculate_streak   # Streak calculation helper

# All routes in this file start with /user and appear under "Users" in the docs
router = APIRouter(prefix="/user", tags=["Users"])


@router.post("/profile")
def update_profile(
    profile_data: schemas.UserProfileCreate,               # Body: weight, height, goal, etc.
    current_user: models.User = Depends(get_current_user), # Who is calling
    db: Session = Depends(get_db)                          # Database session
):
    """
    Save or update the user's physical profile (called after onboarding).

    What goes in:  profile_data (JSON body with weight, height, goal, gender, etc.)
    What comes out: A success message.
    """
    # Overwrite the user's profile fields with the new data
    current_user.weight = profile_data.weight
    current_user.height = profile_data.height
    current_user.fitness_goal = profile_data.goal

    # Only update optional fields if the frontend sent them
    if profile_data.gender:
        current_user.gender = profile_data.gender
    if profile_data.activity_level:
        current_user.activity_level = profile_data.activity_level
    if profile_data.birth_date:
        try:
            # Parse the date string "YYYY-MM-DD" into a Python datetime
            current_user.birth_date = datetime.strptime(profile_data.birth_date, "%Y-%m-%d")
        except ValueError:
            pass  # Silently ignore badly formatted dates

    try:
        db.commit()                    # Save changes to the database
        db.refresh(current_user)       # Re-read the row to confirm updates
        return {"status": "success", "message": "Profile updated!"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")


@router.get("/profile", response_model=schemas.UserProfileResponse)
def get_profile(current_user: models.User = Depends(get_current_user)):
    """
    Return the user's profile data.

    What goes in:  Nothing visible (JWT decoded automatically).
    What comes out: UserProfileResponse with weight, height, goal, streak, etc.
    """
    return schemas.UserProfileResponse(
        weight=current_user.weight,
        height=current_user.height,
        fitness_goal=current_user.fitness_goal,
        gender=current_user.gender,
        activity_level=current_user.activity_level,
        streak=current_user.streak,
        total_workouts=current_user.total_workouts,
        is_premium=current_user.is_premium,
    )


@router.get("/streak", response_model=schemas.StreakResponse)
def get_streak(current_user: models.User = Depends(get_current_user)):
    """
    Return the user's current streak, last activity date, and total workouts.

    What goes in:  Nothing visible.
    What comes out: StreakResponse JSON.
    """
    return schemas.StreakResponse(
        streak=current_user.streak,
        last_activity=current_user.last_activity_date.isoformat() if current_user.last_activity_date else None,
        total_workouts=current_user.total_workouts,
    )


@router.post("/location")
def update_location(
    location_data: schemas.LocationUpdate,                 # Body: latitude, longitude
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Save or update the user's GPS coordinates.
    Used by the geo-motivation feature to find nearby active users.

    What goes in:  latitude and longitude (floats).
    What comes out: A success message.
    """
    if current_user.location:
        # User already has a location row — just update the values
        current_user.location.latitude = location_data.latitude
        current_user.location.longitude = location_data.longitude
        current_user.location.updated_at = datetime.now()
    else:
        # First time — create a brand-new Location row linked to this user
        new_loc = models.Location(
            user_id=current_user.id,
            latitude=location_data.latitude,
            longitude=location_data.longitude,
        )
        db.add(new_loc)

    db.commit()
    return {"status": "success", "message": "Location updated"}
