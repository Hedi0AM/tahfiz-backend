"""
Tahfiz AI — Workouts Router

The largest router — covers everything related to workouts:

Routes:
  - GET  /workout/today                     → fetch today's workout plan with progress
  - POST /workout/log/{plan_exercise_id}    → mark an exercise as "done"
  - GET  /workout/history                   → past 50 completed exercises
  - POST /workout/generate                  → (Premium) AI-generated plan via Gemini
  - POST /workout/extend                    → "Low Energy Mode" — easier version of today
  - GET  /workout/exercises                 → browse the exercise library
  - GET  /workout/exercises/{id}            → single exercise detail with muscles
  - GET  /workout/exercise-categories       → list unique categories (Strength, Cardio…)
  - GET  /workout/featured-plans            → list influencer/celebrity plans
  - GET  /workout/featured-plans/{id}       → full detail of one featured plan
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import models, schemas
from database import get_db
from routers.auth import get_current_user, require_premium  # Auth dependencies
from services.streak_service import update_streak            # Streak update helper
from services.ai_service import generate_workout_plan, generate_easy_plan  # AI helpers

# All routes start with /workout
router = APIRouter(prefix="/workout", tags=["Workouts"])


# ══════════════════════════════════════════════
# TODAY'S WORKOUT
# ══════════════════════════════════════════════

@router.get("/today")
def get_daily_workout(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Fetch the user's workout plan for today, including which exercises
    have already been completed.

    What goes in:  Nothing visible (user identified via JWT).
    What comes out: JSON with workout_day, progress (0–1), and a list
                    of plans each containing exercises with is_completed flags.
    """
    # Figure out what day it is (e.g. "Wednesday")
    today = datetime.now().strftime("%A")

    # Look for plans matching today's day
    plans = db.query(models.WorkoutPlan).filter(
        models.WorkoutPlan.user_id == current_user.id,
        models.WorkoutPlan.day_of_week == today
    ).all()

    # Fallback: if no plan for today, show ALL the user's plans
    if not plans:
        plans = db.query(models.WorkoutPlan).filter(
            models.WorkoutPlan.user_id == current_user.id
        ).all()

    # If the user has no plans at all, return empty data
    if not plans:
        return {
            "user_email": current_user.email,
            "workout_day": today,
            "total_exercises": 0,
            "completed_exercises": 0,
            "progress": 0.0,
            "plans": []
        }

    # ── Build the response with completion status ──
    plan_responses = []
    total_exercises = 0
    completed_exercises = 0

    for plan in plans:
        exercises_resp = []
        for pe in plan.exercises:
            # Check if this specific exercise was logged TODAY
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            is_completed = db.query(models.ActivityLog).filter(
                models.ActivityLog.user_id == current_user.id,
                models.ActivityLog.plan_exercise_id == pe.id,
                models.ActivityLog.created_at >= today_start
            ).first() is not None

            # Get the exercise name from the linked Exercise row
            exercise_name = pe.exercise.name if pe.exercise else f"Exercise #{pe.exercise_id}"

            exercises_resp.append({
                "id": pe.id,
                "exercise_id": pe.exercise_id,
                "exercise_name": exercise_name,
                "sets": pe.sets,
                "reps": pe.reps,
                "rest_seconds": pe.rest_seconds,
                "order_index": pe.order_index,
                "is_completed": is_completed
            })

            total_exercises += 1
            if is_completed:
                completed_exercises += 1

        plan_responses.append({
            "id": plan.id,
            "day_of_week": plan.day_of_week,
            "calorie_goal": plan.calorie_goal,
            "plan_type": plan.plan_type,
            "exercises": exercises_resp
        })

    # Calculate progress as a fraction (0.0 to 1.0)
    progress = (completed_exercises / total_exercises) if total_exercises > 0 else 0.0

    return {
        "user_email": current_user.email,
        "workout_day": today,
        "total_exercises": total_exercises,
        "completed_exercises": completed_exercises,
        "progress": progress,
        "plans": plan_responses
    }


# ══════════════════════════════════════════════
# EXERCISE LOGGING
# ══════════════════════════════════════════════

@router.post("/log/{plan_exercise_id}")
def log_from_plan(
    plan_exercise_id: int,                                   # ID of the PlanExercise row
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mark a planned exercise as completed.
    Creates an ActivityLog entry and updates the user's streak.

    What goes in:  plan_exercise_id (URL path parameter).
    What comes out: Success message with sets/reps details.
    """
    # Find the plan exercise
    plan_item = db.query(models.PlanExercise).filter(
        models.PlanExercise.id == plan_exercise_id
    ).first()

    if not plan_item:
        raise HTTPException(status_code=404, detail="Plan exercise not found")

    # Create a new log entry (copy sets/reps from the plan)
    new_log = models.ActivityLog(
        user_id=current_user.id,
        exercise_id=plan_item.exercise_id,
        plan_exercise_id=plan_item.id,
        sets=plan_item.sets,
        reps=plan_item.reps,
        created_at=datetime.now()
    )

    db.add(new_log)

    # Update the user's streak (consecutive-day counter)
    update_streak(current_user, db)

    db.commit()
    db.refresh(new_log)

    return {
        "status": "success",
        "message": f"Exercise logged!",
        "details": {"sets": plan_item.sets, "reps": plan_item.reps}
    }


# ══════════════════════════════════════════════
# WORKOUT HISTORY
# ══════════════════════════════════════════════

@router.get("/history")
def get_history(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return the user's last 50 completed exercises, newest first.

    What goes in:  Nothing visible.
    What comes out: List of dicts with exercise name, sets, reps, calories, timestamp.
    """
    logs = db.query(models.ActivityLog).filter(
        models.ActivityLog.user_id == current_user.id
    ).order_by(models.ActivityLog.created_at.desc()).limit(50).all()

    result = []
    for log in logs:
        exercise_name = log.exercise.name if log.exercise else "Unknown"
        result.append({
            "id": log.id,
            "exercise_name": exercise_name,
            "sets": log.sets,
            "reps": log.reps,
            "calories_burned": log.calories_burned or 0,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        })

    return result


# ══════════════════════════════════════════════
# AI PLAN GENERATION (Premium)
# ══════════════════════════════════════════════

@router.post("/generate")
def generate_plan(
    request: schemas.WorkoutGenerateRequest,
    current_user: models.User = Depends(require_premium),  # Premium only!
    db: Session = Depends(get_db)
):
    """
    Premium only: Ask Gemini AI to generate a personalised workout plan.

    What goes in:  focus_area, difficulty, duration_minutes.
    What comes out: The generated exercises (saved to the DB automatically).
    """
    plan_data = generate_workout_plan(
        user=current_user,
        focus_area=request.focus_area,
        difficulty=request.difficulty,
        duration_minutes=request.duration_minutes,
        db=db
    )
    return {"status": "success", "message": "AI plan generated!", "plan": plan_data}


@router.post("/extend")
def extend_workout(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Low Energy Mode: Generate an easier version of today's workout.
    Halves the sets and reps, and adds extra rest time.

    What goes in:  Nothing visible.
    What comes out: Modified exercise list with easy_sets and easy_reps.
    """
    easy_plan = generate_easy_plan(user=current_user, db=db)
    return {"status": "success", "message": "Easy plan ready!", "plan": easy_plan}


# ══════════════════════════════════════════════
# EXERCISE LIBRARY (browse & search)
# ══════════════════════════════════════════════

@router.get("/exercises")
def list_exercises(
    category: str = None,    # Optional filter: "Strength", "Cardio"
    q: str = "",             # Optional search query
    db: Session = Depends(get_db)
):
    """
    Browse the exercise library with optional category filter and text search.

    What goes in:  category (optional), q (optional search string).
    What comes out: List of exercise dicts with name, description, difficulty, etc.
    """
    query = db.query(models.Exercise)
    if category:
        query = query.filter(models.Exercise.category == category)
    if q:
        query = query.filter(models.Exercise.name.ilike(f"%{q}%"))  # Case-insensitive search
    exercises = query.order_by(models.Exercise.category, models.Exercise.name).all()

    return [
        {
            "id": e.id,
            "name": e.name,
            "description": e.description,
            "video_url": e.video_url,
            "difficulty": e.difficulty,
            "category": e.category,
        }
        for e in exercises
    ]


@router.get("/exercises/{exercise_id}")
def get_exercise(exercise_id: int, db: Session = Depends(get_db)):
    """
    Get full details for a single exercise, including its target muscles.

    What goes in:  exercise_id (URL path parameter).
    What comes out: Dict with all exercise fields + list of muscle names.
    """
    ex = db.query(models.Exercise).filter(models.Exercise.id == exercise_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Exercise not found")

    # Extract muscle names from the many-to-many relationship
    muscles = [m.name for m in ex.muscles] if ex.muscles else []
    return {
        "id": ex.id, "name": ex.name, "description": ex.description,
        "video_url": ex.video_url, "difficulty": ex.difficulty,
        "category": ex.category, "muscles": muscles,
    }


@router.get("/exercise-categories")
def get_categories(db: Session = Depends(get_db)):
    """
    Return a list of unique exercise categories (e.g. ["Strength", "Cardio"]).

    What goes in:  Nothing.
    What comes out: List of category strings.
    """
    cats = db.query(models.Exercise.category).distinct().all()
    return [c[0] for c in cats if c[0]]


# ══════════════════════════════════════════════
# FEATURED / INFLUENCER PLANS
# ══════════════════════════════════════════════

@router.get("/featured-plans")
def list_featured_plans(db: Session = Depends(get_db)):
    """
    List all available celebrity/influencer workout programmes.

    What goes in:  Nothing.
    What comes out: List of plan summaries (name, creator, difficulty, exercise count).
    """
    plans = db.query(models.FeaturedPlan).all()
    return [
        {
            "id": p.id, "name": p.name, "creator_name": p.creator_name,
            "creator_image_url": p.creator_image_url, "description": p.description,
            "difficulty": p.difficulty, "duration_weeks": p.duration_weeks,
            "category": p.category, "exercise_count": len(p.exercises),
        }
        for p in plans
    ]


@router.get("/featured-plans/{plan_id}")
def get_featured_plan(plan_id: int, db: Session = Depends(get_db)):
    """
    Get the full detail of a featured plan, with exercises grouped by day.

    What goes in:  plan_id (URL path parameter).
    What comes out: Plan info + a "days" dict mapping day names to exercise lists.
    """
    plan = db.query(models.FeaturedPlan).filter(models.FeaturedPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Featured plan not found")

    # Group exercises by day_of_week
    days = {}
    for pe in sorted(plan.exercises, key=lambda x: (x.day_of_week, x.order_index)):
        day = pe.day_of_week
        if day not in days:
            days[day] = []
        days[day].append({
            "id": pe.id, "exercise_name": pe.exercise.name if pe.exercise else "Exercise",
            "exercise_id": pe.exercise_id, "sets": pe.sets, "reps": pe.reps,
            "video_url": pe.exercise.video_url if pe.exercise else None,
        })

    return {
        "id": plan.id, "name": plan.name, "creator_name": plan.creator_name,
        "creator_image_url": plan.creator_image_url, "description": plan.description,
        "difficulty": plan.difficulty, "duration_weeks": plan.duration_weeks,
        "category": plan.category, "days": days,
    }
