
"""
AIR TAXI FLIGHT MANAGEMENT SYSTEM
---------------------------------
Prototype:
- Flight plan generation
- GPS waypoint generation
- Estimated arrival times
- Multi-aircraft conflict detection
- Advisory collision warnings

NOT CERTIFIED FOR REAL-WORLD FLIGHT OPERATIONS.
"""

import json
import math
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from itertools import combinations


# -------------------------------
# CONFIGURATION
# -------------------------------

EARTH_RADIUS = 6371000  # meters

MIN_HORIZONTAL_SEPARATION = 500.0  # meters (demo setting)
MIN_VERTICAL_SEPARATION = 60.0     # meters (demo setting)

TIME_STEP = 2                       # seconds
WAYPOINT_SPACING = 500              # meters


# -------------------------------
# DATA MODELS
# -------------------------------

@dataclass
class Flight:
    aircraft_id: str
    origin_lat: float
    origin_lon: float
    destination_lat: float
    destination_lon: float
    departure_time: str
    cruise_altitude: float
    speed: float  # meters per second


# -------------------------------
# GEOLOCATION
# -------------------------------

def haversine(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance in meters."""

    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * EARTH_RADIUS * math.asin(
        math.sqrt(a)
    )

def interpolate_position(lat1, lon1, lat2, lon2, fraction):

     phi1, lam1 = math.radians(lat1), math.radians(lon1)
    phi2, lam2 = math.radians(lat2), math.radians(lon2)

    delta = 2 * math.asin(math.sqrt(
        math.sin((phi2 - phi1) / 2) ** 2
        + math.cos(phi1) * math.cos(phi2)
        * math.sin((lam2 - lam1) / 2) ** 2
    ))

    if delta < 1e-10:
        return lat1, lon1

   a = math.sin((1 - fraction) * delta) / math.sin(delta)
    b = math.sin(fraction * delta) / math.sin(delta)

   x = (
        a * math.cos(phi1) * math.cos(lam1)
        + b * math.cos(phi2) * math.cos(lam2)
    )

  y = (
        a * math.cos(phi1) * math.sin(lam1)
        + b * math.cos(phi2) * math.sin(lam2)
    )

  z = (
        a * math.sin(phi1)
        + b * math.sin(phi2)
    )


    longitude = math.degrees(math.atan2(y, x))

    return latitude, longitude

# FLIGHT PLAN GENERATOR

 if flight.speed <= 0:
        raise ValueError("Aircraft speed must be positive.")


def generate_flight_plan(flight: Flight):

     if not -90 <= flight.origin_lat <= 90:
        raise ValueError("Invalid origin latitude.")

    if not -90 <= flight.destination_lat <= 90:
        raise ValueError("Invalid destination latitude.")

   if not -180 <= flight.origin_lon <= 180:
        raise ValueError("Invalid origin longitude.")

    if not -180 <= flight.destination_lon <= 180:
        raise ValueError("Invalid destination longitude.")

    if flight.cruise_altitude <= 0:
        raise ValueError("Cruise altitude must be positive.")

    start = datetime.fromisoformat(
        flight.departure_time.replace("Z", "+00:00")
    )

      if start.tzinfo is None:
        raise ValueError("Departure time must include a timezone.")

   start = start.astimezone(timezone.utc)

   distance = haversine(
        flight.origin_lat,
        flight.origin_lon,
        flight.destination_lat,
        flight.destination_lon
    )

      arrival = start + timedelta(seconds=duration)

    waypoint_count = max(
        1, math.ceil(distance / WAYPOINT_SPACING)
    )

    waypoints = []

   for i in range(waypoint_count + 1):

 duration = distance / flight.speed

 fraction = i / waypoint_count

    lat, lon = interpolate_position(
            flight.origin_lat,
            flight.origin_lon,
            flight.destination_lat,
            flight.destination_lon,
            fraction
        )

    
        waypoint_time = start + timedelta(
            seconds=duration * fraction
        )


    waypoints.append(
            Waypoint(
                latitude=lat,
                longitude=lon,
                altitude=flight.cruise_altitude,
                estimated_time=waypoint_time.isoformat()
            )
        ) 

 return {
        "aircraft_id": flight.aircraft_id,
        "distance_meters": round(distance, 2),
        "estimated_duration_seconds": round(duration, 2),
        "departure_time": start.isoformat(),
        "estimated_arrival": arrival.isoformat(),
        "waypoints": [
            asdict(w) for w in waypoints
        ]
    }

    # POSITION PREDICTION

def predict_position(flight, plan, timestamp):

    start = datetime.fromisoformat(
        plan["departure_time"]
    )

    arrival = datetime.fromisoformat(
        plan["estimated_arrival"]
    )

    if timestamp < start or timestamp > arrival:
        return None

    duration = (arrival - start).total_seconds()

    if duration <= 0:
        fraction = 0
    else:
        fraction = (
            timestamp - start
        ).total_seconds() / duration

    lat, lon = interpolate_position(
        flight.origin_lat,
        flight.origin_lon,
        flight.destination_lat,
        flight.destination_lon,
        fraction
    )

    return lat, lon, flight.cruise_altitude

# COLLISION DETECTION


def detect_conflicts(flights, plans):

    
 conflicts = []

      for (flight_a, plan_a), (flight_b, plan_b) in combinations(
        zip(flights, plans), 2
    ):

        start_a = datetime.fromisoformat(
            plan_a["departure_time"]
        )

        end_a = datetime.fromisoformat(
            plan_a["estimated_arrival"]
        )

        start_b = datetime.fromisoformat(
            plan_b["departure_time"]
        )

        end_b = datetime.fromisoformat(
            plan_b["estimated_arrival"]
        )

        overlap_start = max(start_a, start_b)
        overlap_end = min(end_a, end_b)

        if overlap_start > overlap_end:
            continue

         timestamp = overlap_start
        closest_horizontal = float("inf")   
        closest_vertical = float("inf")
        closest_time = None

        conflict_detected = False

        while timestamp <= overlap_end:

            pos_a = predict_position(
                flight_a, plan_a, timestamp
            ) 


     pos_b = predict_position(
                flight_b, plan_b, timestamp
            )

     if pos_a and pos_b:

                horizontal = haversine(
                    pos_a[0], pos_a[1],
                    pos_b[0], pos_b[1]

     if horizontal < closest_horizontal:
                    closest_horizontal = horizontal
                    closest_vertical = vertical
                    closest_time = timestamp

       if (
                    horizontal < MIN_HORIZONTAL_SEPARATION
                    and vertical < MIN_VERTICAL_SEPARATION
                ):
                    conflict_detected = True

              timestamp += timedelta(seconds=TIME_STEP)

        if conflict_detected:

            conflicts.append({
                "aircraft_1": flight_a.aircraft_id,
                "aircraft_2": flight_b.aircraft_id,
                "status": "WARNING",
                "message": "Predicted loss of separation",
                "closest_horizontal_meters": round(
                    closest_horizontal, 2
                ),

                  ),
                "closest_vertical_meters": round(
                    closest_vertical, 2
                ),
