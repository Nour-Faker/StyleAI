"""Current weather and city lookup from Open-Meteo (free, no API key)."""

import logging
import time

import httpx

from app.core.config import get_settings
from app.schemas.weather import City, Weather

logger = logging.getLogger(__name__)

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# WMO weather codes
CONDITIONS = {
    0: "sunny", 1: "mostly sunny", 2: "partly cloudy", 3: "cloudy",
    45: "foggy", 48: "foggy",
    51: "drizzle", 53: "drizzle", 55: "drizzle", 56: "drizzle", 57: "drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 66: "rain", 67: "heavy rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow",
    80: "showers", 81: "showers", 82: "heavy showers", 85: "snow", 86: "heavy snow",
    95: "thunderstorm", 96: "thunderstorm", 99: "thunderstorm",
}  # fmt: skip

_cache: dict[tuple[float, float], tuple[float, Weather]] = {}


class CityLookupFailed(Exception):
    """The geocoding service could not be reached."""


def get_weather(latitude: float, longitude: float) -> Weather | None:
    """Current weather, or None when the service can't be reached."""
    key = (round(latitude, 2), round(longitude, 2))
    cached = _cache.get(key)
    if cached and time.monotonic() - cached[0] < get_settings().weather_cache_ttl_seconds:
        return cached[1]
    try:
        weather = _fetch(latitude, longitude)
    except (httpx.HTTPError, KeyError, ValueError) as error:
        logger.warning("Weather unavailable: %s", error)
        return None
    _cache[key] = (time.monotonic(), weather)
    return weather


def _fetch(latitude: float, longitude: float) -> Weather:
    response = httpx.get(
        FORECAST_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,apparent_temperature,precipitation_probability,"
            "wind_speed_10m,weather_code",
            "wind_speed_unit": "kmh",
        },
        timeout=8.0,
    )
    response.raise_for_status()
    current = response.json()["current"]
    return Weather(
        temperature_c=round(current["temperature_2m"]),
        feels_like_c=round(current["apparent_temperature"]),
        rain_probability_pct=round(current["precipitation_probability"] or 0),
        wind_kmh=round(current["wind_speed_10m"]),
        condition=CONDITIONS.get(current["weather_code"], "cloudy"),
    )


def find_city(name: str) -> City | None:
    """Best match for a city name, or None if there is none."""
    try:
        response = httpx.get(
            GEOCODING_URL, params={"name": name, "count": 1, "language": "fr"}, timeout=8.0
        )
        response.raise_for_status()
        results = response.json().get("results")
    except (httpx.HTTPError, ValueError) as error:
        raise CityLookupFailed(str(error)) from error
    if not results:
        return None
    best = results[0]
    return City(city=best["name"], latitude=best["latitude"], longitude=best["longitude"])
