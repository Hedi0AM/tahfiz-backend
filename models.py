"""
Tahfiz AI — SQLAlchemy Models (Database Tables)

Every class in this file represents one table in the MySQL database.
SQLAlchemy reads these classes and auto-generates the corresponding
SQL CREATE TABLE statements.

Key concepts used here:
  - Column()       → defines a single column (field) in a table.
  - ForeignKey()   → links one table to another (like a pointer).
  - relationship() → lets you access related objects in Python
                      (e.g. user.workout_plans returns a list).
  - Table()        → used for many-to-many join tables that don't
                      need their own class.

The tables are organised into groups:
  1. Identity        — User, Location
  2. Exercise Library — Exercise, Muscle (+ join table)
  3. Workout Planning — WorkoutPlan, PlanExercise
  4. Activity Tracking — ActivityLog
  5. Nutrition        — Nutrition (food DB), NutritionLog (user's diary)
  6. Payments         — Payment
  7. Notifications    — NotificationTemplate
  8. Featured Plans   — FeaturedPlan, FeaturedPlanExercise
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Table, Text
from sqlalchemy.orm import relationship
from database import Base       # The parent class every table inherits from
import datetime

# ──────────────────────────────────────────────
# Association Table: Exercise <-> Muscle (Many-to-Many)
# ──────────────────────────────────────────────
# One exercise can target several muscles, and one muscle can
# be trained by many exercises.  This "join table" stores those links.
# It doesn't need its own Python class because it only holds IDs.
exercise_muscles = Table(
    "exercise_muscles",       # Name of the table in MySQL
    Base.metadata,
    Column("exercise_id", Integer, ForeignKey("exercises.id"), primary_key=True),
    Column("muscle_id", Integer, ForeignKey("muscles.id"), primary_key=True),
    Column("is_primary", Boolean, default=True)  # True = main muscle, False = secondary
)


# ══════════════════════════════════════════════
# 1. IDENTITY ENTITIES
# ══════════════════════════════════════════════

class User(Base):
    """Represents a registered user.  Stores credentials, physical profile, and retention stats."""
    __tablename__ = "users"

    # --- Core identity ---
    id = Column(Integer, primary_key=True, index=True)          # Unique user ID (auto-incremented)
    full_name = Column(String(100))                             # Display name
    email = Column(String(100), unique=True, index=True)        # Login email (must be unique)
    password_hash = Column(String(255))                         # Bcrypt hash of the password
    is_premium = Column(Boolean, default=False)                 # True if the user has paid for Premium
    created_at = Column(DateTime, default=datetime.datetime.now) # Account creation timestamp

    # --- Physical profile (filled during onboarding) ---
    birth_date = Column(DateTime, nullable=True)                # Date of birth (optional)
    gender = Column(String(20), nullable=True)                  # "Male" or "Female"
    weight = Column(Float, nullable=True)                       # Weight in kilograms
    height = Column(Float, nullable=True)                       # Height in centimetres
    fitness_goal = Column(String(100), nullable=True)           # e.g. "Weight Loss", "Muscle Gain"
    activity_level = Column(String(50), nullable=True)          # e.g. "sedentary", "active"

    # --- Retention / Psychology ---
    streak = Column(Integer, default=0)                         # Consecutive days of activity
    last_activity_date = Column(DateTime, nullable=True)        # When the user last logged a workout
    total_workouts = Column(Integer, default=0)                 # Lifetime workout count

    # --- Relationships (ORM shortcuts to related tables) ---
    location = relationship("Location", back_populates="user", uselist=False)  # 1:1 with Location
    workout_plans = relationship("WorkoutPlan", back_populates="user")         # 1:N with WorkoutPlan
    activity_logs = relationship("ActivityLog", back_populates="user")         # 1:N with ActivityLog
    nutrition_logs = relationship("NutritionLog", back_populates="user")       # 1:N with NutritionLog
    payments = relationship("Payment", back_populates="user")                  # 1:N with Payment


class Location(Base):
    """Stores the user's last known GPS position for the geo-motivation feature."""
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))           # Which user this location belongs to
    latitude = Column(Float)                                    # GPS latitude
    longitude = Column(Float)                                   # GPS longitude
    timezone = Column(String(50))                               # e.g. "Africa/Tunis"
    updated_at = Column(DateTime, default=datetime.datetime.now,
                        onupdate=datetime.datetime.now)         # Auto-updates on every change

    user = relationship("User", back_populates="location")      # Back-link to User


# ══════════════════════════════════════════════
# 2. EXERCISE LIBRARY
# ══════════════════════════════════════════════

class Exercise(Base):
    """One exercise in the library (e.g. "Bench Press").  Shared across all users."""
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))                                  # e.g. "Bench Press"
    description = Column(String(500))                           # Short explanation of the movement
    video_url = Column(String(255), nullable=True)              # YouTube link for a demo video
    difficulty = Column(String(50))                             # "Beginner", "Intermediate", "Advanced"
    category = Column(String(50), nullable=True)                # "Strength", "Cardio", "Flexibility"

    # Many-to-many link to Muscle via the exercise_muscles join table
    muscles = relationship("Muscle", secondary=exercise_muscles, back_populates="exercises")


class Muscle(Base):
    """One muscle or muscle group (e.g. "Chest", "Biceps")."""
    __tablename__ = "muscles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))                                  # e.g. "Chest"
    muscle_group = Column(String(100))                          # Grouping: "Legs", "Push", "Pull", "Core"

    # Back-link to exercises that train this muscle
    exercises = relationship("Exercise", secondary=exercise_muscles, back_populates="muscles")


# ══════════════════════════════════════════════
# 3. WORKOUT PLANNING
# ══════════════════════════════════════════════

class WorkoutPlan(Base):
    """A user's workout plan for a specific day of the week (e.g. "Monday — Push")."""
    __tablename__ = "workout_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))           # Owner of this plan
    day_of_week = Column(String(20))                            # e.g. "Monday"
    calorie_goal = Column(Integer, nullable=True)               # Target calories to burn
    plan_type = Column(String(20), default="free")              # "free" (rule-based) or "ai" (Gemini)
    name = Column(String(255), nullable=True)                   # e.g. "Push", "Pull", "Legs"
    created_at = Column(DateTime, default=datetime.datetime.now)

    user = relationship("User", back_populates="workout_plans")
    exercises = relationship("PlanExercise", back_populates="plan")  # 1:N exercises in this plan


class PlanExercise(Base):
    """One exercise inside a WorkoutPlan, with prescribed sets, reps, and rest."""
    __tablename__ = "plan_exercises"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("workout_plans.id"))   # Which plan this belongs to
    exercise_id = Column(Integer, ForeignKey("exercises.id"))   # Which exercise from the library
    sets = Column(Integer)                                      # Number of sets to perform
    reps = Column(Integer)                                      # Number of reps per set
    rest_seconds = Column(Integer, default=60)                  # Seconds to rest between sets
    order_index = Column(Integer, default=0)                    # Display order (0 = first)

    plan = relationship("WorkoutPlan", back_populates="exercises")
    exercise = relationship("Exercise")                         # Direct link to Exercise details


# ══════════════════════════════════════════════
# 4. ACTIVITY TRACKING
# ══════════════════════════════════════════════

class ActivityLog(Base):
    """Records a completed exercise — one row per exercise the user finishes."""
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plan_exercise_id = Column(Integer, ForeignKey("plan_exercises.id"), nullable=True)  # Links back to the plan
    exercise_id = Column(Integer, ForeignKey("exercises.id"))   # Which exercise was done
    sets = Column(Integer)                                      # Actual sets completed
    reps = Column(Integer)                                      # Actual reps completed
    calories_burned = Column(Float, default=0.0)                # Estimated calories burned
    created_at = Column(DateTime, default=datetime.datetime.now)

    user = relationship("User", back_populates="activity_logs")
    exercise = relationship("Exercise")


# ══════════════════════════════════════════════
# 5. NUTRITION
# ══════════════════════════════════════════════

class Nutrition(Base):
    """Food database — stores macro info for known foods (shared, not per-user)."""
    __tablename__ = "nutrition"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)                      # e.g. "Grilled Chicken Breast"
    calories = Column(Float)                                    # kcal
    protein = Column(Float)                                     # grams
    carbs = Column(Float)                                       # grams
    fats = Column(Float)                                        # grams
    serving_size = Column(String(50), default="100g")           # e.g. "1 cup", "100g"
    category = Column(String(50), nullable=True)                # "Fruit", "Protein", "Tunisian", etc.
    image_url = Column(String(255), nullable=True)              # URL to a photo of the food


class NutritionLog(Base):
    """One entry in a user's daily food diary (what they ate and when)."""
    __tablename__ = "nutrition_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    nutrition_id = Column(Integer, ForeignKey("nutrition.id"), nullable=True)  # Links to food DB entry
    food_name = Column(String(100))                             # Name (may be free-text)
    calories = Column(Float)
    protein = Column(Float)
    carbs = Column(Float)
    fats = Column(Float)
    meal_type = Column(String(20))                              # "breakfast", "lunch", "dinner", "snack"
    quantity = Column(Float, default=1.0)                       # e.g. 2 servings
    logged_at = Column(DateTime, default=datetime.datetime.now)

    user = relationship("User", back_populates="nutrition_logs")
    nutrition = relationship("Nutrition")                       # Link to the reference food entry


# ══════════════════════════════════════════════
# 6. PAYMENTS
# ══════════════════════════════════════════════

class Payment(Base):
    """Tracks a payment transaction for a premium subscription."""
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    transaction_id = Column(String(100), unique=True, nullable=True)  # Unique ID from the gateway
    amount = Column(Float)                                             # How much was charged
    currency = Column(String(10), default="TND")                       # Tunisian Dinar
    status = Column(String(20), default="pending")                     # "pending", "completed", "failed"
    plan_type = Column(String(50))                                     # "monthly" or "yearly"
    gateway = Column(String(50), default="flouci")                     # "flouci" or "d17"
    created_at = Column(DateTime, default=datetime.datetime.now)

    user = relationship("User", back_populates="payments")


# ══════════════════════════════════════════════
# 7. NOTIFICATIONS
# ══════════════════════════════════════════════

class NotificationTemplate(Base):
    """Reusable message templates for push notifications (geo-motivation, streaks, etc.)."""
    __tablename__ = "notification_templates"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50))               # "geo_motivation", "streak_alert", "reminder"
    title = Column(String(100))             # Short title shown in the notification
    message_template = Column(Text)         # Body with placeholders like {user_name}
    is_active = Column(Boolean, default=True)  # Can be toggled off without deleting


# ══════════════════════════════════════════════
# 8. FEATURED / INFLUENCER PLANS
# ══════════════════════════════════════════════

class FeaturedPlan(Base):
    """A curated workout programme created by a fitness influencer or celebrity."""
    __tablename__ = "featured_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150))                                  # e.g. "Chris Bumstead's Push/Pull/Legs"
    creator_name = Column(String(100))                          # Influencer's name
    creator_image_url = Column(String(500), nullable=True)      # Avatar / photo URL
    description = Column(Text, nullable=True)                   # Long description of the programme
    difficulty = Column(String(50))                             # "Beginner", "Intermediate", "Advanced"
    duration_weeks = Column(Integer, default=4)                 # How many weeks the plan spans
    category = Column(String(50))                               # "Bodybuilding", "Athletic", etc.

    exercises = relationship("FeaturedPlanExercise", back_populates="plan")


class FeaturedPlanExercise(Base):
    """One exercise inside a featured plan, assigned to a specific day."""
    __tablename__ = "featured_plan_exercises"

    id = Column(Integer, primary_key=True, index=True)
    featured_plan_id = Column(Integer, ForeignKey("featured_plans.id"))
    exercise_id = Column(Integer, ForeignKey("exercises.id"))
    day_of_week = Column(String(20))                            # e.g. "Monday"
    sets = Column(Integer)
    reps = Column(Integer)
    order_index = Column(Integer, default=0)                    # Display order within the day

    plan = relationship("FeaturedPlan", back_populates="exercises")
    exercise = relationship("Exercise")