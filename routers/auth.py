"""
Tahfiz AI — Auth Router

Handles everything related to user identity:
  - POST /register  → create a new account
  - POST /login     → verify credentials, return a JWT token
  - GET  /me        → return the currently logged-in user's info

Also exposes two *dependency functions* used across ALL other routers:
  - get_current_user()  → decodes the JWT to find out who's calling
  - require_premium()   → blocks non-premium users from AI features
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt
import httpx  # Added for asynchronous HTTP requests to n8n
import models, auth_utils, schemas
from database import get_db
from config import SECRET_KEY, ALGORITHM

router = APIRouter(tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# ══════════════════════════════════════════════
# DEPENDENCY FUNCTIONS
# ══════════════════════════════════════════════

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def require_premium(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_premium:
        raise HTTPException(status_code=403, detail="Premium subscription required")
    return current_user

# ══════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════

@router.post("/register")
async def register_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user account and trigger the n8n welcome email workflow.
    """
    # 1. Duplicate check
    existing = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2. Hash the password
    hashed_pw = auth_utils.hash_password(user_data.password)

    # 3. Create and save the user
    new_user = models.User(
        email=user_data.email,
        password_hash=hashed_pw,
        full_name=user_data.full_name,
        is_premium=False 
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # ══════════════════════════════════════════════
        # N8N WEBHOOK TRIGGER
        # ══════════════════════════════════════════════
        # URL uses the 'n8n' service name defined in your Docker network
        n8n_webhook_url = "http://n8n:5678/webhook/welcome-email"
        
        payload = {
            "email": new_user.email,
            "full_name": new_user.full_name or "Athlete",
            "app_name": "Tahfiz AI"
        }

        async with httpx.AsyncClient() as client:
            try:
                # We use a timeout to ensure the user isn't stuck if n8n is slow
                await client.post(n8n_webhook_url, json=payload, timeout=2.0)
            except Exception as webhook_err:
                # We log the error but do NOT crash the registration.
                # The user is already saved in the DB at this point.
                print(f"n8n Webhook Failed: {webhook_err}")

        return {"message": "User created successfully", "user_id": new_user.id}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@router.post("/login", response_model=schemas.TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth_utils.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = auth_utils.create_access_token(data={"sub": user.email, "id": user.id})

    return schemas.TokenResponse(
        access_token=access_token,
        is_premium=user.is_premium,
        user_name=user.full_name or "User"
    )

@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user
