import os
from functools import lru_cache
from math import atan2, cos, radians, sin, sqrt

import airportsdata
import requests
from dotenv import load_dotenv
from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders import Nominatim

load_dotenv()

API_KEY = os.environ.get("AVIATIONSTACK_API_KEY")
AIRPORTS = airportsdata.load("IATA")
_geocoder = Nominatim(user_agent="ai-travel-planner")
_geocode = RateLimiter(_geocoder.geocode, min_delay_seconds=1, max_retries=1)


@lru_cache(maxsize=128)
def _location_coordinates(location):
    result = _geocode(location, exactly_one=True, timeout=10)
    if result is None:
        raise ValueError(f"Could not find the location '{location}'. Include its city and state/country.")
    return result.latitude, result.longitude


def _distance_km(latitude, longitude, airport):
    airport_latitude = radians(float(airport["lat"]))
    airport_longitude = radians(float(airport["lon"]))
    latitude = radians(latitude)
    longitude = radians(longitude)
    delta_latitude = airport_latitude - latitude
    delta_longitude = airport_longitude - longitude
    value = (
        sin(delta_latitude / 2) ** 2
        + cos(latitude) * cos(airport_latitude) * sin(delta_longitude / 2) ** 2
    )
    return 6371 * 2 * atan2(sqrt(value), sqrt(1 - value))


def _nearest_airport(location):
    latitude, longitude = _location_coordinates(location)
    airport = min(
        AIRPORTS.values(),
        key=lambda item: _distance_km(latitude, longitude, item),
    )
    return airport


def search_flights(origin, destination):
    if not API_KEY:
        raise RuntimeError("AVIATIONSTACK_API_KEY is not set.")

    origin_airport = _nearest_airport(origin)
    destination_airport = _nearest_airport(destination)
    url = "https://api.apilayer.net/aviationstack/v1/flights"
    params = {
        "access_key": API_KEY,
        "dep_iata": origin_airport["iata"],
        "arr_iata": destination_airport["iata"],
        "limit": 5,
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    if "error" in data:
        error = data["error"]
        details = error.get("info", str(error)) if isinstance(error, dict) else str(error)
        raise RuntimeError(f"AviationStack request failed: {details}")

    route = (
        f"Nearest airports: {origin_airport['name']} ({origin_airport['iata']}) "
        f"to {destination_airport['name']} ({destination_airport['iata']})."
    )
    flights = []

    for flight in data.get("data", [])[:5]:
        airline = (flight.get("airline") or {}).get("name", "Unknown")
        departure = (flight.get("departure") or {}).get("airport", "Unknown")
        arrival = (flight.get("arrival") or {}).get("airport", "Unknown")
        status = flight.get("flight_status", "Unknown")

        flights.append(
            f"""
Airline: {airline}
Departure: {departure}
Arrival: {arrival}
Status: {status}
"""
        )

    if not flights:
        return f"{route}\nNo flights were returned for this route."

    return f"{route}\n" + "\n".join(flights)