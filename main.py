"""
Tahfiz AI — FastAPI Entry Point

This is the FIRST file that runs when the backend starts.
It does four things:
  1. Creates the FastAPI "app" object (the web server).
  2. Configures CORS so the Flutter mobile app can talk to this server.
  3. Auto-creates all database tables defined in models.py.
  4. Registers (includes) every feature-specific router so the API
     has endpoints like /register, /workout/today, /nutrition/log, etc.

Think of this file as the "table of contents" — it doesn't contain
much logic itself; it just wires everything together.
"""

from fastapi import FastAPI                        # The web framework we use to build the API
from fastapi.middleware.cors import CORSMiddleware  # Middleware that allows cross-origin requests
import models                                      # All database table definitions
from database import engine                        # The SQLAlchemy engine (DB connection)
from config import APP_NAME, APP_VERSION           # App metadata from config.py
from routers import auth, users, workouts, nutrition, payments  # Feature routers
from services.ai_service import chat_with_spotter, create_free_plan  # AI helper functions
from routers.auth import get_current_user, require_premium  # Auth dependency functions
from fastapi import Depends                        # FastAPI's dependency-injection helper
from sqlalchemy.orm import Session                 # Type hint for database sessions
from database import get_db                        # Provides a DB session per request
import schemas                                     # Pydantic models for request validation

# ──────────────────────────────────────────────
# 1. Create the FastAPI application instance
# ──────────────────────────────────────────────
# 'title' and 'version' appear in the auto-generated API docs at /docs.
app = FastAPI(title=APP_NAME, version=APP_VERSION)
origins = [
    "http://localhost",
    "http://localhost:8000",
    "https://substance-debug-rambling.ngrok-free.dev", # Add this wildcard
]
# ──────────────────────────────────────────────
# 2. CORS (Cross-Origin Resource Sharing)
# ──────────────────────────────────────────────
# Browsers and apps block requests to a different domain by default.
# This middleware tells them "it's okay, allow requests from anywhere".
# allow_origins=["*"] means ANY origin can connect (fine for dev).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # Which domains can call us (all, for now)
    allow_credentials=True,    # Allow cookies / auth headers
    allow_methods=["*"],       # Allow GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],       # Allow any HTTP header
)

# ──────────────────────────────────────────────
# 3. Create all database tables automatically
# ──────────────────────────────────────────────
# This reads every class in models.py that inherits from Base
# and creates matching tables in MySQL if they don't exist yet.
models.Base.metadata.create_all(bind=engine)

# ──────────────────────────────────────────────
# 4. Include feature routers
# ──────────────────────────────────────────────
# Each router file adds a group of related endpoints.
# For example, auth.router adds /register, /login, /me.
app.include_router(auth.router)       # Registration, login, token validation
app.include_router(users.router)      # Profile, streak, location
app.include_router(workouts.router)   # Today's workout, exercise log, AI plans
app.include_router(nutrition.router)  # Food database, meal logging, AI scan
app.include_router(payments.router)   # Payment initiation, callback, status


# ──────────────────────────────────────────────
# 5. Additional top-level endpoints
# ──────────────────────────────────────────────

@app.get("/")
def root():
    """
    Health-check endpoint — just confirms the server is running.

    What goes in:  Nothing.
    What comes out: A small JSON with the app name, version, and status.
    """
    return {"app": APP_NAME, "version": APP_VERSION, "status": "running"}


@app.post("/chat")
def chat(
    msg: schemas.ChatMessage,                            # The user's message (validated by Pydantic)
    current_user: models.User = Depends(require_premium), # Only premium users can use this
):
    """
    Send a message to the AI "Spotter" chatbot.

    What goes in:
        msg.message (str) — what the user typed.
        msg.context (str) — "workout", "nutrition", or "general".
        current_user      — injected automatically; must be premium.

    What comes out:
        dict with 'reply' (AI's response) and 'suggestions' (quick-reply buttons).
    """
    result = chat_with_spotter(msg.message, current_user, msg.context or "general")
    return result


@app.post("/generate-free-plan")
def gen_free_plan(
    current_user: models.User = Depends(get_current_user),  # Any logged-in user
    db: Session = Depends(get_db),                          # Database session
):
    """
    Generate a static (non-AI) workout plan based on the user's fitness goal.
    Called right after onboarding so the user has exercises immediately.

    What goes in:  current_user (injected), db session (injected).
    What comes out: dict with "status" and a list of created plans per day.
    """
    plans = create_free_plan(current_user, db)
    return {"status": "success", "plans_created": plans}