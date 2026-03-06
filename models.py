from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship
from database import Base
import datetime

# Middle-man table for Exercise <-> Muscle
exercise_muscles = Table(
    "exercise_muscles",
    Base.metadata,
    Column("exercise_id", Integer, ForeignKey("exercises.id"), primary_key=True),
    Column("muscle_id", Integer, ForeignKey("muscles.id"), primary_key=True),
    Column("is_primary", Boolean, default=True)
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255))
    is_premium = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    # "uselist=False" makes it 1:1 (One user, one profile)
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    location = relationship("Location", back_populates="user", uselist=False)

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    birth_date = Column(DateTime)
    gender = Column(String(20))
    height = Column(Float)
    fitness_goal = Column(String(100))

    user = relationship("User", back_populates="profile")

class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    latitude = Column(Float)
    longitude = Column(Float)
    timezone = Column(String(50))

    user = relationship("User", back_populates="location")
    
class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    description = Column(String(500))
    video_url = Column(String(255))
    difficulty = Column(String(50))

    # This connects to Muscle through the middle-man table
    muscles = relationship("Muscle", secondary=exercise_muscles, back_populates="exercises")

class Muscle(Base):
    __tablename__ = "muscles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    muscle_group = Column(String(100)) # e.g., "Legs", "Push"

    exercises = relationship("Exercise", secondary=exercise_muscles, back_populates="muscles")
    
class WorkoutPlan(Base):
    __tablename__ = "workout_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    day_of_week = Column(String(20)) # e.g., "Monday"
    calorie_goal = Column(Integer)

    # Relationship to the specific exercises in this plan
    exercises = relationship("PlanExercise", back_populates="plan")

class PlanExercise(Base):
    __tablename__ = "plan_exercises"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("workout_plans.id"))
    exercise_id = Column(Integer, ForeignKey("exercises.id"))
    target_sets = Column(Integer)
    target_reps = Column(Integer)

    plan = relationship("WorkoutPlan", back_populates="exercises")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plan_exercise_id = Column(Integer, ForeignKey("plan_exercises.id"))
    actual_reps = Column(Integer)
    weight_used = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.now)