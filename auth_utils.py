"""
Tahfiz AI — Authentication Utilities

This file contains helper functions for two security tasks:
  1. Password hashing  — turning a plain-text password into a
     scrambled string that can't be reversed.  We store only the
     hash in the database, never the real password.
  2. JWT creation — building a signed "access token" that the
     frontend sends with every request to prove who the user is.
"""

from passlib.context import CryptContext   # Library for password hashing (bcrypt)
import jwt                                 # Library for creating / decoding JSON Web Tokens
from datetime import datetime, timedelta   # For calculating token expiry times
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES  # Our app settings


def create_access_token(data: dict):
    """
    Build a signed JWT (JSON Web Token) for a user.

    What goes in (parameters):
        data (dict): A dictionary with user info to embed in the token,
                     e.g. {"sub": "user@email.com", "id": 42}.

    What comes out (return value):
        str: A long encoded string (the JWT) that the frontend stores
             and sends back as a "Bearer" token in the Authorization header.

    How it works:
        1. Copy the input so we don't change the original.
        2. Add an "exp" (expiration) timestamp 24 hours from now.
        3. Sign everything with our SECRET_KEY using the HS256 algorithm.
    """
    to_encode = data.copy()                                           # Make a safe copy
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)  # 24 h from now
    to_encode.update({"exp": expire})                                 # Embed expiry in the token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)  # Sign & encode
    return encoded_jwt


# ──────────────────────────────────────────────
# Password Hashing (bcrypt)
# ──────────────────────────────────────────────
# CryptContext manages the hashing scheme.
# "bcrypt" is an industry-standard algorithm that automatically
# adds a random "salt" so identical passwords produce different hashes.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str):
    """
    Turn a plain-text password into a bcrypt hash.

    What goes in:  password (str) — the user's chosen password.
    What comes out: str — the hashed version to store in the database.
    """
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    """
    Check whether a plain-text password matches a stored hash.

    What goes in:
        plain_password  (str) — what the user just typed.
        hashed_password (str) — the hash we saved at registration.

    What comes out:
        bool — True if they match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)