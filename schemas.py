"""
Tahfiz AI — Pydantic Schemas (Request / Response Validation)

Pydantic schemas act as "contracts" between the frontend and backend.
When the Flutter app sends data to the API, Pydantic checks that
the data has the right shape, types, and values BEFORE our code
even runs.  If anything is wrong, FastAPI automatically returns
a clear error message.

Schemas are also used to control what the API *returns* — so we
never accidentally leak sensitive fields like password_hash.

Naming convention:
  - ...Create  → used when the frontend sends NEW data.
  - ...Response → used to shape what the API sends back.
"""

from pydantic import EmailStr, BaseModel  # EmailStr validates email format automatically
from typing import Optional, List         # For optional fields and lists
from datetime import datetime             # For timestamp fields


# ══════════════════════════════════════════════
# AUTH SCHEMAS
# ══════════════════════════════════════════════

class UserCreate(BaseModel):
    """Validates the data sent when a new user registers."""
    email: EmailStr                         # Must be a valid email address
    password: str                           # Plain-text password (will be hashed server-side)
    full_name: Optional[str] = "New User"   # Display name — defaults to "New User" if omitted

class TokenResponse(BaseModel):
    """Shape of the JSON returned after a successful login."""
    access_token: str                       # The JWT string the frontend stores
    token_type: str = "bearer"              # Always "bearer" for OAuth2 compatibility
    is_premium: bool                        # True if the user has a paid subscription
    user_name: str                          # Shown in the app's greeting

class UserResponse(BaseModel):
    """Shape of user data returned by the GET /me endpoint."""
    id: int
    email: str
    full_name: Optional[str] = None
    is_premium: bool = False
    streak: Optional[int] = 0
    total_workouts: Optional[int] = 0
    gender: Optional[str] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    fitness_goal: Optional[str] = None
    activity_level: Optional[str] = None

    class Config:
        from_attributes = True  # Allows Pydantic to read data directly from SQLAlchemy model objects


# ══════════════════════════════════════════════
# PROFILE / ONBOARDING SCHEMAS
# ══════════════════════════════════════════════

class UserProfileCreate(BaseModel):
    """Data collected during the onboarding wizard (4-step form)."""
    weight: float                               # In kilograms
    height: float                               # In centimetres
    goal: str                                   # e.g. "Weight Loss", "Muscle Gain", "Endurance"
    gender: Optional[str] = None                # "Male" or "Female"
    birth_date: Optional[str] = None            # Format: "YYYY-MM-DD"
    activity_level: Optional[str] = "moderate"  # "sedentary", "light", "moderate", "active", etc.

class UserProfileResponse(BaseModel):
    """Shape of the profile data returned by GET /user/profile."""
    weight: Optional[float]
    height: Optional[float]
    fitness_goal: Optional[str]
    gender: Optional[str]
    activity_level: Optional[str]
    streak: int
    total_workouts: int
    is_premium: bool

    class Config:
        from_attributes = True

class LocationUpdate(BaseModel):
    """GPS coordinates sent from the mobile app."""
    latitude: float
    longitude: float

class StreakResponse(BaseModel):
    """Streak info shown on the profile and dashboard."""
    streak: int                                 # Current streak in days
    last_activity: Optional[str]                # ISO timestamp of last workout
    total_workouts: int                         # Lifetime workout count


# ══════════════════════════════════════════════
# EXERCISE & WORKOUT SCHEMAS
# ══════════════════════════════════════════════

class ExerciseResponse(BaseModel):
    """Shape of a single exercise returned from the library."""
    id: int
    name: str
    description: Optional[str]
    difficulty: Optional[str]
    category: Optional[str]
    muscles: List[str] = []                     # List of muscle names, e.g. ["Chest", "Triceps"]

    class Config:
        from_attributes = True

class PlanExerciseResponse(BaseModel):
    """One exercise inside a workout plan, including completion status."""
    id: int
    exercise_id: int
    exercise_name: str
    sets: int
    reps: int
    rest_seconds: int
    order_index: int
    is_completed: bool = False                  # True if the user already logged it today

    class Config:
        from_attributes = True

class WorkoutPlanResponse(BaseModel):
    """A full workout plan for one day (e.g. Monday)."""
    id: int
    day_of_week: str
    calorie_goal: Optional[int]
    plan_type: str                              # "free" or "ai"
    exercises: List[PlanExerciseResponse] = []

    class Config:
        from_attributes = True

class DailyWorkoutResponse(BaseModel):
    """Aggregated view of today's workout with progress percentage."""
    user_email: str
    workout_day: str                            # e.g. "Wednesday"
    total_exercises: int
    completed_exercises: int
    progress: float                             # 0.0 to 1.0
    plans: List[WorkoutPlanResponse]

class ActivityLogCreate(BaseModel):
    """Data sent when the user manually logs an exercise completion."""
    exercise_id: int
    sets_completed: int
    reps_completed: int
    calories_burned: Optional[float] = 0.0

class ActivityLogResponse(BaseModel):
    """Shape of a single entry in the workout history."""
    id: int
    exercise_name: str
    sets: int
    reps: int
    calories_burned: float
    created_at: datetime

    class Config:
        from_attributes = True

class WorkoutGenerateRequest(BaseModel):
    """Request body when asking the AI to generate a custom workout."""
    focus_area: Optional[str] = None            # "legs", "upper_body", "full_body"
    difficulty: Optional[str] = None            # "easy", "moderate", "hard"
    duration_minutes: Optional[int] = 45        # Target workout duration


# ══════════════════════════════════════════════
# NUTRITION SCHEMAS
# ══════════════════════════════════════════════

class NutritionResponse(BaseModel):
    """Shape of a food item returned from the database search."""
    id: int
    name: str
    calories: float
    protein: float
    carbs: float
    fats: float
    serving_size: str
    category: Optional[str]

    class Config:
        from_attributes = True

class NutritionLogCreate(BaseModel):
    """Data sent when the user logs a food item to their diary."""
    food_name: str
    calories: float
    protein: float
    carbs: float
    fats: float
    meal_type: str          # "breakfast", "lunch", "dinner", "snack"
    quantity: float = 1.0   # Number of servings (e.g. 2 = double the macros)
    nutrition_id: Optional[int] = None  # Optional link to the food database entry

class NutritionLogResponse(BaseModel):
    """Shape of one meal entry returned from the daily log."""
    id: int
    food_name: str
    calories: float
    protein: float
    carbs: float
    fats: float
    meal_type: str
    quantity: float
    logged_at: datetime

    class Config:
        from_attributes = True

class DailyNutritionSummary(BaseModel):
    """Aggregated nutrition totals for the current day."""
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fats: float
    meals: List[NutritionLogResponse]
    calorie_goal: float = 2000.0               # Default; overridden per user


# ══════════════════════════════════════════════
# PAYMENT SCHEMAS
# ══════════════════════════════════════════════

class PaymentInitiate(BaseModel):
    """Data sent to start a payment flow."""
    plan_type: str          # "monthly" or "yearly"
    gateway: str = "flouci" # Payment provider: "flouci" or "d17"

class PaymentResponse(BaseModel):
    """Shape of a payment record returned to the frontend."""
    id: int
    transaction_id: Optional[str]
    amount: float
    currency: str
    status: str             # "pending", "completed", "failed"
    plan_type: str
    gateway: str
    created_at: datetime

    class Config:
        from_attributes = True

class PaymentCallback(BaseModel):
    """Data sent by the payment gateway's webhook after processing."""
    transaction_id: str
    status: str             # "completed" or "failed"


# ══════════════════════════════════════════════
# CHAT / AI SCHEMAS
# ══════════════════════════════════════════════

class ChatMessage(BaseModel):
    """A message the user sends to the AI Spotter chatbot."""
    message: str                              # The user's text
    context: Optional[str] = None             # "workout", "nutrition", or "general"

class ChatResponse(BaseModel):
    """The AI's reply plus suggested quick-reply buttons."""
    reply: str
    suggestions: List[str] = []               # e.g. ["Show my workout", "Track nutrition"]