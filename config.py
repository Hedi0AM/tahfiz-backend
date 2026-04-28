"""
Tahfiz AI — Central Configuration

This file holds every setting the backend needs in one place.
Think of it as the "control panel" for the whole server.
Instead of scattering secret keys and URLs across many files,
we keep them all here so they're easy to find and change.

How it works:
  - os.getenv("NAME", "default") tries to read a value from
    the computer's environment variables first.
  - If the variable isn't set, it falls back to the default value
    written as the second argument.
  - This way, you can override settings in production without
    touching the code.
"""
import os  # 'os' lets Python talk to the operating system (read env vars, etc.)

# ──────────────────────────────────────────────
# Database Connection
# ──────────────────────────────────────────────
# DATABASE_URL tells SQLAlchemy *how* to connect to MySQL.
# Format: "driver://user:password@host:port/database_name"
# "root:@127.0.0.1:3306" means user=root, no password, localhost, port 3306.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password123@db:3306/tahfiz_db"
)

# ──────────────────────────────────────────────
# JWT (JSON Web Token) Authentication
# ──────────────────────────────────────────────
# SECRET_KEY is used to digitally sign the JWT tokens.
# Anyone who knows this key can forge tokens, so keep it private!
SECRET_KEY = os.getenv("SECRET_KEY", "TAHFIZ_SUPER_SECRET_KEY_2026")

# ALGORITHM is the signing method. HS256 is a common, secure choice.
ALGORITHM = "HS256"

# How long a login token stays valid (in minutes). 1440 min = 24 hours.
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

# ──────────────────────────────────────────────
# Gemini AI (Google's Large Language Model)
# ──────────────────────────────────────────────
# GEMINI_API_KEY authenticates our app with Google's Gemini service.
# The AI generates personalised workout plans and powers the "Spotter" chatbot.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyB8pv60Xbjmi-fFpC-Nzlhk7aybeMCvieM")

# Which Gemini model to use. "gemini-2.0-flash" is fast and cost-effective.
GEMINI_MODEL = "gemini-2.0-flash"

# ──────────────────────────────────────────────
# Geo-Motivation (Nearby-User Notifications)
# ──────────────────────────────────────────────
# If another user within this radius (in km) completes a workout,
# we send a motivational notification to nearby users.
GEO_RADIUS_KM = 5  # Radius for nearby user notifications

# ──────────────────────────────────────────────
# Payment Gateway (Tunisian Flouci / D17)
# ──────────────────────────────────────────────
# These tokens authenticate our app with the Flouci payment API.
# "sandbox" values are used during development (no real money moves).
FLOUCI_APP_TOKEN = os.getenv("FLOUCI_APP_TOKEN", "sandbox_token")
FLOUCI_APP_SECRET = os.getenv("FLOUCI_APP_SECRET", "sandbox_secret")

# The base URL of the Flouci REST API.
FLOUCI_BASE_URL = "https://developers.flouci.com/api"

# ──────────────────────────────────────────────
# General App Settings
# ──────────────────────────────────────────────
APP_NAME = "Tahfiz AI"       # Displayed in API docs and health-check endpoint
APP_VERSION = "1.0.0"        # Semantic version of this backend release
DEBUG = os.getenv("DEBUG", "True").lower() == "true"  # True = show verbose SQL logs
