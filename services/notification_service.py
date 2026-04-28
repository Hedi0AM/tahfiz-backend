"""
Tahfiz AI — Notification Service

Handles push notifications for psychological engagement features:

1. Geo-Motivation  → "Someone nearby just worked out!"
2. Streak Alerts   → "Don't break your streak!"
3. Workout Reminders → "Time to train!"

Uses the Haversine formula to calculate real-world distance between
GPS coordinates (latitude/longitude) to find "nearby" users.

Note: This is currently a SERVER-SIDE implementation.
In production, you'd integrate Firebase Cloud Messaging (FCM)
or Apple Push Notifications (APN) to actually deliver the push.
"""

from sqlalchemy.orm import Session
from datetime import datetime
import math
import models
from config import GEO_RADIUS_KM  # Default: 5 km


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the distance between two GPS points on Earth.
    Uses the Haversine formula (accounts for Earth's curvature).

    What goes in:  Two pairs of latitude/longitude (in degrees).
    What comes out: Distance in kilometres (float).
    """
    R = 6371  # Earth's radius in kilometres

    # Convert degrees to radians (math functions expect radians)
    lat1_r, lat2_r = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    # Haversine formula
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(lat1_r) * math.cos(lat2_r) * math.sin(dlon / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def find_nearby_users(user: models.User, db: Session, radius_km: float = GEO_RADIUS_KM):
    """
    Find users who have a saved location within `radius_km` of the given user.

    What goes in:  user, db session, radius (default 5 km).
    What comes out: list of (User, distance_km) tuples.
    """
    if not user.location:
        return []

    all_locations = db.query(models.Location).filter(
        models.Location.user_id != user.id
    ).all()

    nearby = []
    for loc in all_locations:
        dist = haversine_distance(
            user.location.latitude, user.location.longitude,
            loc.latitude, loc.longitude
        )
        if dist <= radius_km:
            nearby.append((loc.user, round(dist, 1)))

    return nearby


def send_geo_motivation(user: models.User, db: Session):
    """
    After a user completes a workout, notify nearby users.

    What goes in:  the user who just worked out, db session.
    What comes out: dict with status and count of notifications sent.
    """
    nearby = find_nearby_users(user, db)
    if not nearby:
        return {"status": "no_nearby_users", "notifications_sent": 0}

    # Load the geo_motivation template
    template = db.query(models.NotificationTemplate).filter(
        models.NotificationTemplate.type == "geo_motivation",
        models.NotificationTemplate.is_active == True
    ).first()

    if not template:
        return {"status": "no_template", "notifications_sent": 0}

    notifications_sent = 0
    for nearby_user, distance in nearby:
        # Fill in the template placeholders
        message = template.message_template.format(
            user_name=user.full_name or "Someone",
            distance=distance
        )
        # TODO: Send via FCM / APN in production
        print(f"📱 → {nearby_user.full_name}: {template.title} — {message}")
        notifications_sent += 1

    return {"status": "success", "notifications_sent": notifications_sent}
