"""
Tahfiz AI — AI Service

The brain of the app. Contains all AI-related logic:

1. create_free_plan()       → rule-based workout for free-tier users
2. generate_workout_plan()  → Gemini AI plan for premium users
3. generate_easy_plan()     → "Low Energy Mode" — halves today's workout
4. chat_with_spotter()      → AI chatbot powered by Gemini
5. _fallback_chat()         → static responses when Gemini is unavailable

The service tries to import Google's Gemini SDK. If it fails
(missing library or bad API key), it sets GEMINI_AVAILABLE=False
and all premium features gracefully fall back to rule-based logic.
"""

from sqlalchemy.orm import Session
import models
from datetime import datetime

# ── Try to load the Gemini AI SDK ──
# If the library isn't installed or the key is invalid, we continue
# without AI — free-tier logic still works perfectly.
try:
    import google.generativeai as genai
    from config import GEMINI_API_KEY
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel("gemini-2.0-flash")
    GEMINI_AVAILABLE = True
except Exception:
    GEMINI_AVAILABLE = False
    gemini_model = None


# ══════════════════════════════════════════════
# 1. FREE-TIER: Rule-Based Plan Templates
# ══════════════════════════════════════════════
# These static templates map a fitness goal to exercises for 3 days.
# Free users get these plans without any AI involvement.

GOAL_TEMPLATES = {
    "weight loss": {
        "Monday": [
            {"name": "Jumping Jacks", "sets": 3, "reps": 20},
            {"name": "Burpees", "sets": 3, "reps": 10},
            {"name": "Mountain Climbers", "sets": 3, "reps": 15},
            {"name": "High Knees", "sets": 3, "reps": 20},
        ],
        "Wednesday": [
            {"name": "Bodyweight Squats", "sets": 3, "reps": 15},
            {"name": "Lunges", "sets": 3, "reps": 12},
            {"name": "Plank", "sets": 3, "reps": 30},
            {"name": "Crunches", "sets": 3, "reps": 15},
        ],
        "Friday": [
            {"name": "Push Ups", "sets": 3, "reps": 12},
            {"name": "Tricep Dips", "sets": 3, "reps": 10},
            {"name": "Box Jumps", "sets": 3, "reps": 12},
            {"name": "Burpees", "sets": 3, "reps": 10},
        ],
    },
    "muscle gain": {
        "Monday": [
            {"name": "Bench Press", "sets": 4, "reps": 8},
            {"name": "Incline Dumbbell Press", "sets": 3, "reps": 10},
            {"name": "Push Ups", "sets": 3, "reps": 15},
            {"name": "Tricep Dips", "sets": 3, "reps": 12},
        ],
        "Wednesday": [
            {"name": "Barbell Squats", "sets": 4, "reps": 8},
            {"name": "Leg Press", "sets": 3, "reps": 10},
            {"name": "Lunges", "sets": 3, "reps": 12},
            {"name": "Calf Raises", "sets": 3, "reps": 15},
        ],
        "Friday": [
            {"name": "Pull Ups", "sets": 4, "reps": 8},
            {"name": "Barbell Rows", "sets": 3, "reps": 10},
            {"name": "Barbell Curl", "sets": 3, "reps": 12},
            {"name": "Face Pulls", "sets": 3, "reps": 15},
        ],
    },
    "endurance": {
        "Monday": [
            {"name": "Jump Rope", "sets": 3, "reps": 50},
            {"name": "Burpees", "sets": 3, "reps": 12},
            {"name": "Mountain Climbers", "sets": 3, "reps": 20},
            {"name": "Plank", "sets": 3, "reps": 45},
        ],
        "Wednesday": [
            {"name": "Box Jumps", "sets": 3, "reps": 15},
            {"name": "Bodyweight Squats", "sets": 3, "reps": 20},
            {"name": "High Knees", "sets": 3, "reps": 30},
            {"name": "Jumping Jacks", "sets": 3, "reps": 30},
        ],
        "Friday": [
            {"name": "Burpees", "sets": 3, "reps": 15},
            {"name": "Mountain Climbers", "sets": 3, "reps": 25},
            {"name": "Jump Rope", "sets": 3, "reps": 60},
            {"name": "Plank", "sets": 3, "reps": 60},
        ],
    },
}


def create_free_plan(user: models.User, db: Session):
    """
    Generate a static workout plan based on the user's fitness goal.
    Picks a template from GOAL_TEMPLATES and saves it to the DB.

    What goes in:
        user — the User object (we read fitness_goal from it).
        db   — database session.
    What comes out:
        list of dicts like [{"day": "Monday", "exercises": 4}, ...]
    """
    goal = (user.fitness_goal or "muscle gain").lower()
    template = GOAL_TEMPLATES.get(goal, GOAL_TEMPLATES["muscle gain"])

    created_plans = []
    for day, exercises in template.items():
        # Skip if a plan for this day already exists
        existing = db.query(models.WorkoutPlan).filter(
            models.WorkoutPlan.user_id == user.id,
            models.WorkoutPlan.day_of_week == day
        ).first()
        if existing:
            continue

        # Create the WorkoutPlan row
        plan = models.WorkoutPlan(
            user_id=user.id,
            day_of_week=day,
            calorie_goal=300 if goal == "weight loss" else 500,
            plan_type="free"
        )
        db.add(plan)
        db.flush()  # Get the plan.id before adding exercises

        # Add each exercise to the plan
        for idx, ex_data in enumerate(exercises):
            exercise = db.query(models.Exercise).filter(
                models.Exercise.name == ex_data["name"]
            ).first()
            if not exercise:
                exercise = models.Exercise(
                    name=ex_data["name"],
                    description=f"Standard {ex_data['name'].lower()} exercise",
                    difficulty="Intermediate"
                )
                db.add(exercise)
                db.flush()

            plan_ex = models.PlanExercise(
                plan_id=plan.id,
                exercise_id=exercise.id,
                sets=ex_data["sets"],
                reps=ex_data["reps"],
                rest_seconds=60,
                order_index=idx
            )
            db.add(plan_ex)
        created_plans.append({"day": day, "exercises": len(exercises)})

    db.commit()
    return created_plans


# ══════════════════════════════════════════════
# 2. PREMIUM: Gemini AI Workout Generation
# ══════════════════════════════════════════════

def generate_workout_plan(user, focus_area, difficulty, duration_minutes, db):
    """
    Ask Gemini to create a custom workout. Falls back to free plan if AI fails.

    What goes in:  user profile, focus area, difficulty, duration, db session.
    What comes out: dict with generated exercises (saved to DB automatically).
    """
    if not GEMINI_AVAILABLE:
        return {"generated_by": "fallback", "plans_created": create_free_plan(user, db)}

    prompt = f"""You are a professional fitness coach. Create a workout plan for:
- Goal: {user.fitness_goal or 'general fitness'}
- Weight: {user.weight or 70}kg, Height: {user.height or 170}cm
- Focus: {focus_area or 'full body'}
- Difficulty: {difficulty or 'moderate'}
- Duration: {duration_minutes or 45} minutes

Return ONLY a JSON array of exercises. Each exercise should have:
"name", "sets" (int), "reps" (int), "rest_seconds" (int)

Example: [{{"name": "Bench Press", "sets": 4, "reps": 8, "rest_seconds": 90}}]"""

    try:
        response = gemini_model.generate_content(prompt)
        import json
        text = response.text.strip()
        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        exercises = json.loads(text)

        today = datetime.now().strftime("%A")
        plan = models.WorkoutPlan(
            user_id=user.id, day_of_week=today,
            calorie_goal=400, plan_type="ai"
        )
        db.add(plan)
        db.flush()

        for idx, ex in enumerate(exercises):
            exercise = db.query(models.Exercise).filter(
                models.Exercise.name == ex["name"]
            ).first()
            if not exercise:
                exercise = models.Exercise(name=ex["name"], difficulty=difficulty or "Intermediate")
                db.add(exercise)
                db.flush()

            db.add(models.PlanExercise(
                plan_id=plan.id, exercise_id=exercise.id,
                sets=ex.get("sets", 3), reps=ex.get("reps", 10),
                rest_seconds=ex.get("rest_seconds", 60), order_index=idx
            ))

        db.commit()
        return {"generated_by": "gemini", "exercises": exercises}
    except Exception as e:
        return {"generated_by": "fallback", "error": str(e), "plans_created": create_free_plan(user, db)}


# ══════════════════════════════════════════════
# 3. LOW ENERGY MODE
# ══════════════════════════════════════════════

def generate_easy_plan(user, db):
    """
    Halve today's sets/reps and add 30s extra rest.

    What goes in:  user, db session.
    What comes out: dict with modified exercise list.
    """
    today = datetime.now().strftime("%A")
    plans = db.query(models.WorkoutPlan).filter(
        models.WorkoutPlan.user_id == user.id,
        models.WorkoutPlan.day_of_week == today
    ).all()

    easy_exercises = []
    for plan in plans:
        for pe in plan.exercises:
            easy_exercises.append({
                "id": pe.id,
                "exercise_name": pe.exercise.name if pe.exercise else "Exercise",
                "original_sets": pe.sets,
                "original_reps": pe.reps,
                "easy_sets": max(1, pe.sets // 2),
                "easy_reps": max(1, pe.reps // 2),
                "rest_seconds": pe.rest_seconds + 30,
            })
    return {"mode": "low_energy", "day": today, "exercises": easy_exercises}


# ══════════════════════════════════════════════
# 4. AI SPOTTER CHATBOT
# ══════════════════════════════════════════════

def chat_with_spotter(message, user, context="general"):
    """
    Send a message to the Gemini-powered chatbot.

    What goes in:  message (str), user object, context ("workout"/"nutrition"/"general").
    What comes out: dict with 'reply' and 'suggestions'.
    """
    if not GEMINI_AVAILABLE:
        return _fallback_chat(message, user, context)

    system_prompt = f"""You are "Spotter", a motivational AI fitness coach inside the Tahfiz fitness app.
User profile: {user.full_name}, Goal: {user.fitness_goal or 'general fitness'},
Weight: {user.weight or 'unknown'}kg, Streak: {user.streak} days.

Rules:
- Be encouraging, use emojis, keep responses concise (2-3 sentences max)
- Give specific actionable fitness/nutrition advice
- Reference their streak and goals to motivate them
- If asked about food, provide calorie/macro estimates
- Context: {context}"""

    try:
        response = gemini_model.generate_content(f"{system_prompt}\n\nUser: {message}")
        return {
            "reply": response.text.strip(),
            "suggestions": ["Show my workout", "Track nutrition", "Show my progress"]
        }
    except Exception:
        return _fallback_chat(message, user, context)


def _fallback_chat(message, user, context):
    """Static responses when Gemini is unavailable."""
    responses = {
        "workout": {
            "reply": f"Great question, {user.full_name}! Based on your {user.fitness_goal or 'fitness'} goals, "
                     f"I'd recommend focusing on compound movements today. Consistency beats intensity! 💪",
            "suggestions": ["Show today's workout", "I need an easier plan", "What muscles should I focus on?"]
        },
        "nutrition": {
            "reply": f"Hey {user.full_name}! For your goals, aim for about {int((user.weight or 70) * 1.6)}g protein per day. "
                     f"Want me to suggest some meals? 🥗",
            "suggestions": ["Log my meal", "What should I eat?", "Scan my food"]
        },
        "general": {
            "reply": f"Hey {user.full_name}! 💪 You're on a {user.streak}-day streak! Keep it up! "
                     f"What would you like to work on today?",
            "suggestions": ["Start my workout", "Track nutrition", "Show my progress"]
        },
    }
    return responses.get(context, responses["general"])
