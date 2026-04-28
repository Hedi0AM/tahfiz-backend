"""
Tahfiz AI — Seed Data Script

This script fills the database with initial/starter data so the app
has content right away.  You run it ONCE after setting up the database.

It inserts:
  - 12 muscles  (Chest, Triceps, Back, Biceps, etc.)
  - 25 exercises (Push-ups, Bench Press, Squats, etc.) with muscle links
  - 20 foods    (Grilled Chicken, Brown Rice, Tunisian dishes, etc.)
  - 3 notification templates (geo-motivation, streak, reminder)

Safety: Each insert checks if the item already exists (by name/type)
so running the script multiple times won't create duplicates.
"""

from database import SessionLocal, engine  # DB session factory and engine
import models                               # All table classes

# Make sure all tables exist before inserting data
models.Base.metadata.create_all(bind=engine)


def seed():
    """
    Main function: opens a DB session, inserts all starter data, then closes.

    What goes in:  Nothing (reads everything from the hardcoded lists below).
    What comes out: Nothing (prints a success message when done).
    """
    db = SessionLocal()

    # ──────────────────────────────────────────
    # 1. MUSCLES — the body parts exercises target
    # ──────────────────────────────────────────
    # Each tuple is (muscle_name, group).
    # Groups: "Push" = chest/shoulders/triceps, "Pull" = back/biceps, etc.
    muscle_data = [
        ("Chest", "Push"), ("Triceps", "Push"), ("Shoulders", "Push"),
        ("Back", "Pull"), ("Biceps", "Pull"), ("Forearms", "Pull"),
        ("Quadriceps", "Legs"), ("Hamstrings", "Legs"), ("Glutes", "Legs"),
        ("Calves", "Legs"), ("Core", "Core"), ("Abs", "Core"),
    ]

    # Dictionary to remember muscle objects so we can link them to exercises later
    muscles = {}
    for name, group in muscle_data:
        # Check if this muscle already exists in the DB
        m = db.query(models.Muscle).filter(models.Muscle.name == name).first()
        if not m:
            # Create a new Muscle row
            m = models.Muscle(name=name, muscle_group=group)
            db.add(m)
            db.flush()  # flush() assigns an ID without committing the full transaction
        muscles[name] = m  # Store reference for exercise linking

    # ──────────────────────────────────────────
    # 2. EXERCISES — the movement library
    # ──────────────────────────────────────────
    # Each tuple: (name, description, difficulty, category, [muscle names])
    exercises = [
        ("Push-ups", "Classic push-up for chest and triceps", "Beginner", "Strength", ["Chest", "Triceps"]),
        ("Bench Press", "Barbell bench press", "Intermediate", "Strength", ["Chest", "Triceps", "Shoulders"]),
        ("Incline Dumbbell Press", "Incline press targeting upper chest", "Intermediate", "Strength", ["Chest", "Shoulders"]),
        ("Pull-ups", "Bodyweight pull-up", "Intermediate", "Strength", ["Back", "Biceps"]),
        ("Barbell Rows", "Bent-over barbell row", "Intermediate", "Strength", ["Back", "Biceps"]),
        ("Dumbbell Curls", "Standing dumbbell curls", "Beginner", "Strength", ["Biceps"]),
        ("Face Pulls", "Cable face pulls for rear delts", "Beginner", "Strength", ["Shoulders", "Back"]),
        ("Barbell Squats", "Back squat with barbell", "Intermediate", "Strength", ["Quadriceps", "Glutes"]),
        ("Leg Press", "Machine leg press", "Beginner", "Strength", ["Quadriceps", "Glutes"]),
        ("Lunges", "Walking or stationary lunges", "Beginner", "Strength", ["Quadriceps", "Glutes", "Hamstrings"]),
        ("Calf Raises", "Standing calf raises", "Beginner", "Strength", ["Calves"]),
        ("Bodyweight Squats", "Air squats", "Beginner", "Strength", ["Quadriceps", "Glutes"]),
        ("Plank", "Isometric core hold (reps = seconds)", "Beginner", "Strength", ["Core", "Abs"]),
        ("Bicycle Crunches", "Alternating crunch movement", "Beginner", "Strength", ["Abs", "Core"]),
        ("Burpees", "Full-body explosive movement", "Intermediate", "Cardio", ["Core", "Quadriceps", "Chest"]),
        ("Jumping Jacks", "Classic jumping jacks", "Beginner", "Cardio", ["Core"]),
        ("Mountain Climbers", "Alternating knee drives in plank", "Beginner", "Cardio", ["Core", "Quadriceps"]),
        ("High Knees", "Running in place with high knees", "Beginner", "Cardio", ["Core", "Quadriceps"]),
        ("Jump Squats", "Explosive squat jumps", "Intermediate", "Cardio", ["Quadriceps", "Glutes"]),
        ("Tricep Dips", "Bodyweight dips for triceps", "Beginner", "Strength", ["Triceps", "Chest"]),
        ("Jump Rope", "Skipping rope (reps = seconds)", "Beginner", "Cardio", ["Calves", "Core"]),
        ("Box Jumps", "Plyometric box jumps", "Intermediate", "Cardio", ["Quadriceps", "Glutes"]),
        ("Running (Treadmill)", "Treadmill running (reps = minutes)", "Beginner", "Cardio", ["Quadriceps", "Hamstrings"]),
        ("Cycling", "Stationary or outdoor cycling (reps = minutes)", "Beginner", "Cardio", ["Quadriceps", "Hamstrings"]),
        ("Swimming", "Swimming laps (reps = minutes)", "Intermediate", "Cardio", ["Back", "Shoulders", "Core"]),
    ]

    for name, desc, diff, cat, muscle_names in exercises:
        # Skip if exercise already exists
        ex = db.query(models.Exercise).filter(models.Exercise.name == name).first()
        if not ex:
            ex = models.Exercise(name=name, description=desc, difficulty=diff, category=cat)
            # Link this exercise to its target muscles
            for mn in muscle_names:
                if mn in muscles:
                    ex.muscles.append(muscles[mn])
            db.add(ex)

    # ──────────────────────────────────────────
    # 3. NUTRITION DATABASE — food items with macros
    # ──────────────────────────────────────────
    # Each tuple: (name, calories, protein_g, carbs_g, fats_g, serving_size, category)
    # Includes both international staples and Tunisian foods.
    foods = [
        ("Grilled Chicken Breast", 165, 31, 0, 3.6, "100g", "Protein"),
        ("Brown Rice", 216, 5, 45, 1.8, "1 cup", "Grain"),
        ("Banana", 105, 1.3, 27, 0.4, "1 medium", "Fruit"),
        ("Egg (Boiled)", 78, 6, 0.6, 5.3, "1 large", "Protein"),
        ("Greek Yogurt", 100, 17, 6, 0.7, "1 cup", "Dairy"),
        ("Oatmeal", 150, 5, 27, 2.5, "1 cup cooked", "Grain"),
        ("Tuna (Canned)", 120, 26, 0, 1, "100g", "Protein"),
        ("Brik (Tunisian)", 250, 8, 22, 15, "1 piece", "Tunisian"),
        ("Couscous", 176, 6, 36, 0.3, "1 cup", "Grain"),
        ("Lablabi", 300, 15, 40, 8, "1 bowl", "Tunisian"),
        ("Ojja", 220, 12, 8, 16, "1 serving", "Tunisian"),
        ("Mechouia Salad", 80, 2, 8, 5, "1 serving", "Tunisian"),
        ("Almonds", 164, 6, 6, 14, "28g", "Nuts"),
        ("Sweet Potato", 103, 2, 24, 0.1, "1 medium", "Vegetable"),
        ("Salmon", 208, 20, 0, 13, "100g", "Protein"),
        ("Avocado", 240, 3, 12, 22, "1 medium", "Fruit"),
        ("Olive Oil", 119, 0, 0, 14, "1 tbsp", "Fat"),
        ("Dates", 66, 0.4, 18, 0, "2 pieces", "Fruit"),
        ("Harissa Chicken", 200, 28, 3, 9, "150g", "Tunisian"),
        ("Shakshuka", 190, 10, 12, 12, "1 serving", "Tunisian"),
    ]

    for name, cal, pro, carb, fat, serv, cat in foods:
        f = db.query(models.Nutrition).filter(models.Nutrition.name == name).first()
        if not f:
            db.add(models.Nutrition(
                name=name, calories=cal, protein=pro, carbs=carb,
                fats=fat, serving_size=serv, category=cat
            ))

    # ──────────────────────────────────────────
    # 4. NOTIFICATION TEMPLATES — reusable push-notification messages
    # ──────────────────────────────────────────
    # {user_name} and {distance} are placeholders filled at send time.
    templates = [
        ("geo_motivation", "Someone nearby is crushing it! 🔥",
         "{user_name} just completed a workout {distance}km from you. Time to move!"),
        ("streak_alert", "Don't break your streak! ⚡",
         "You're on a streak! Log a workout today to keep it going."),
        ("reminder", "Time to train! 💪",
         "Your workout is waiting. Let's get it done today!"),
    ]

    for t, title, msg in templates:
        nt = db.query(models.NotificationTemplate).filter(
            models.NotificationTemplate.type == t
        ).first()
        if not nt:
            db.add(models.NotificationTemplate(
                type=t, title=title, message_template=msg, is_active=True
            ))

    # Save all changes to the database in one go
    db.commit()
    db.close()
    print("✅ Seed data inserted successfully!")


# ──────────────────────────────────────────────
# Entry point: run this file directly to seed the DB
# Usage:  python seed_data.py
# ──────────────────────────────────────────────
if __name__ == "__main__":
    seed()
