"""
Tahfiz AI — Database Connection Setup

This file creates the "bridge" between Python and the MySQL database.
It uses a library called SQLAlchemy, which lets us write Python classes
instead of raw SQL queries to create tables and manipulate data.

Three main things are set up here:
  1. engine   — the actual connection to MySQL (like plugging in a cable).
  2. Session  — a "conversation" with the database (open it, do work, close it).
  3. Base     — the parent class that every database table inherits from.
"""

from sqlalchemy import create_engine                   # Creates the connection engine
from sqlalchemy.ext.declarative import declarative_base  # Provides the Base class for models
from sqlalchemy.orm import sessionmaker                # Factory that produces Session objects
from config import DATABASE_URL, DEBUG                 # Import our connection string & debug flag

# ──────────────────────────────────────────────
# 1. Create the Engine
# ──────────────────────────────────────────────
# The engine is the starting point for any SQLAlchemy application.
# 'echo=DEBUG' makes it print every SQL statement when DEBUG is True,
# which is very helpful during development.
engine = create_engine(DATABASE_URL, echo=DEBUG)

# ──────────────────────────────────────────────
# 2. Create a Session factory
# ──────────────────────────────────────────────
# A Session is like a shopping cart: you add changes to it,
# and they only become permanent when you call commit().
# autocommit=False  → we control when changes are saved.
# autoflush=False   → changes aren't sent to DB until we explicitly say so.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ──────────────────────────────────────────────
# 3. The Base class — all table models inherit from this
# ──────────────────────────────────────────────
# When we write `class User(Base): ...` in models.py,
# SQLAlchemy knows that User is a database table.
Base = declarative_base()

# ──────────────────────────────────────────────
# 4. Dependency for FastAPI routes
# ──────────────────────────────────────────────
def get_db():
    """
    Opens a new database session for a single API request,
    and automatically closes it when the request is finished.

    FastAPI calls this function via 'Depends(get_db)' in route
    parameters. The 'yield' keyword lets FastAPI borrow the
    session, and the 'finally' block guarantees cleanup.

    Parameters: None
    Yields:     A SQLAlchemy Session object.
    Returns:    Nothing (cleanup only).
    """
    db = SessionLocal()   # Open a new session
    try:
        yield db          # Hand the session to the route function
    finally:
        db.close()        # Always close, even if an error occurred