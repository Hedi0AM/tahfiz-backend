"""
Tahfiz AI — Nutrition Router

Manages everything related to food and meal tracking:

Routes:
  - GET  /nutrition/database       → search the food database (requires auth)
  - POST /nutrition/log            → manually log a food item to today's diary
  - GET  /nutrition/log            → get today's meal log with macro summary
  - POST /nutrition/scan           → (Premium) AI food scanner placeholder
  - GET  /nutrition/browse         → browse foods with category filter (public)
  - GET  /nutrition/food-categories→ list unique food categories
  - GET  /nutrition/{food_id}      → get full detail for one food item
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import models, schemas
from database import get_db
from routers.auth import get_current_user, require_premium

# All routes start with /nutrition
router = APIRouter(prefix="/nutrition", tags=["Nutrition"])


# ══════════════════════════════════════════════
# FOOD DATABASE SEARCH (authenticated)
# ══════════════════════════════════════════════

@router.get("/database")
def search_food(
    q: str = "",                                            # Search query (optional)
    current_user: models.User = Depends(get_current_user),  # Must be logged in
    db: Session = Depends(get_db)
):
    """
    Search the food database by name. Returns up to 20 results.

    What goes in:  q (search string, e.g. "chicken").
    What comes out: List of food items with calories, protein, carbs, fats.
    """
    query = db.query(models.Nutrition)
    if q:
        # ilike = case-Insensitive LIKE search (SQL)
        query = query.filter(models.Nutrition.name.ilike(f"%{q}%"))
    foods = query.limit(20).all()

    return [
        {
            "id": f.id,
            "name": f.name,
            "calories": f.calories,
            "protein": f.protein,
            "carbs": f.carbs,
            "fats": f.fats,
            "serving_size": f.serving_size,
            "category": f.category,
        }
        for f in foods
    ]


# ══════════════════════════════════════════════
# MEAL LOGGING
# ══════════════════════════════════════════════

@router.post("/log")
def log_food(
    food_data: schemas.NutritionLogCreate,                  # Body: food details + meal type
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually log a food item to the user's daily journal.
    Macros are multiplied by quantity (e.g. 2 servings = double calories).

    What goes in:  food_name, calories, protein, carbs, fats, meal_type, quantity.
    What comes out: Success message + the new log entry's ID.
    """
    # Create a NutritionLog row with quantity-adjusted macros
    new_log = models.NutritionLog(
        user_id=current_user.id,
        nutrition_id=food_data.nutrition_id,
        food_name=food_data.food_name,
        calories=food_data.calories * food_data.quantity,   # Scale by quantity
        protein=food_data.protein * food_data.quantity,
        carbs=food_data.carbs * food_data.quantity,
        fats=food_data.fats * food_data.quantity,
        meal_type=food_data.meal_type,
        quantity=food_data.quantity,
        logged_at=datetime.now()
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)

    return {"status": "success", "message": f"{food_data.food_name} logged!", "log_id": new_log.id}


@router.get("/log")
def get_daily_log(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get today's nutrition log with a macro summary and calorie goal.

    What goes in:  Nothing visible.
    What comes out: total_calories, total_protein, total_carbs, total_fats,
                    calorie_goal, and a list of individual meals.
    """
    # Only look at meals logged TODAY (from midnight onwards)
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    logs = db.query(models.NutritionLog).filter(
        models.NutritionLog.user_id == current_user.id,
        models.NutritionLog.logged_at >= today_start
    ).order_by(models.NutritionLog.logged_at).all()

    # Sum up all macros
    total_cal = sum(l.calories for l in logs)
    total_pro = sum(l.protein for l in logs)
    total_carb = sum(l.carbs for l in logs)
    total_fat = sum(l.fats for l in logs)

    # Build the list of individual meal entries
    meals = [
        {
            "id": l.id,
            "food_name": l.food_name,
            "calories": l.calories,
            "protein": l.protein,
            "carbs": l.carbs,
            "fats": l.fats,
            "meal_type": l.meal_type,
            "quantity": l.quantity,
            "logged_at": l.logged_at.isoformat() if l.logged_at else None,
        }
        for l in logs
    ]

    # ── Calculate personalised calorie goal ──
    # A simple formula based on weight and fitness goal.
    calorie_goal = 2000.0  # Default
    if current_user.weight and current_user.fitness_goal:
        if current_user.fitness_goal.lower() == "weight loss":
            calorie_goal = current_user.weight * 24      # Deficit
        elif current_user.fitness_goal.lower() == "muscle gain":
            calorie_goal = current_user.weight * 32      # Surplus
        else:
            calorie_goal = current_user.weight * 28      # Maintenance

    return {
        "total_calories": total_cal,
        "total_protein": total_pro,
        "total_carbs": total_carb,
        "total_fats": total_fat,
        "calorie_goal": calorie_goal,
        "meals": meals
    }


# ══════════════════════════════════════════════
# AI FOOD SCANNER (Premium — placeholder)
# ══════════════════════════════════════════════

@router.post("/scan")
def scan_food(
    current_user: models.User = Depends(require_premium),  # Premium only!
    db: Session = Depends(get_db)
):
    """
    Premium: Accept a food image and identify the food via AI Computer Vision.
    Currently returns a PLACEHOLDER response.  The real CV model will be
    integrated here later.

    What goes in:  (future: an image file upload)
    What comes out: Identified food name, confidence score, and macros.
    """
    # TODO: Accept image upload and run through the custom CV model
    return {
        "status": "success",
        "identified_food": "Grilled Chicken Breast",
        "confidence": 0.92,
        "nutrition": {
            "calories": 165,
            "protein": 31,
            "carbs": 0,
            "fats": 3.6,
            "serving_size": "100g"
        },
        "message": "Food identified! Add to your log?"
    }


# ══════════════════════════════════════════════
# FOOD DATABASE BROWSE (public — no auth needed for browse)
# ══════════════════════════════════════════════

@router.get("/browse")
def browse_food(
    category: str = None,   # Optional category filter
    q: str = "",            # Optional search
    db: Session = Depends(get_db)
):
    """
    Browse the food database with optional category filter.
    Unlike /database, this doesn't require authentication.

    What goes in:  category (optional), q (optional search).
    What comes out: List of food items including image URLs.
    """
    query = db.query(models.Nutrition)
    if category:
        query = query.filter(models.Nutrition.category == category)
    if q:
        query = query.filter(models.Nutrition.name.ilike(f"%{q}%"))
    foods = query.order_by(models.Nutrition.category, models.Nutrition.name).all()

    return [
        {
            "id": f.id, "name": f.name, "calories": f.calories,
            "protein": f.protein, "carbs": f.carbs, "fats": f.fats,
            "serving_size": f.serving_size, "category": f.category,
            "image_url": f.image_url,
        }
        for f in foods
    ]


@router.get("/food-categories")
def get_food_categories(db: Session = Depends(get_db)):
    """
    Return a list of unique food categories (e.g. ["Protein", "Grain", "Tunisian"]).

    What goes in:  Nothing.
    What comes out: List of category strings.
    """
    cats = db.query(models.Nutrition.category).distinct().all()
    return [c[0] for c in cats if c[0]]


@router.get("/{food_id}")
def get_food_detail(food_id: int, db: Session = Depends(get_db)):
    """
    Get full nutritional detail for a single food item.

    What goes in:  food_id (URL path parameter).
    What comes out: All fields including image_url.
    """
    food = db.query(models.Nutrition).filter(models.Nutrition.id == food_id).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return {
        "id": food.id, "name": food.name, "calories": food.calories,
        "protein": food.protein, "carbs": food.carbs, "fats": food.fats,
        "serving_size": food.serving_size, "category": food.category,
        "image_url": food.image_url,
    }
