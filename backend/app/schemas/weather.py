from pydantic import BaseModel


class Weather(BaseModel):
    temperature_c: int
    feels_like_c: int
    rain_probability_pct: int
    wind_kmh: int
    condition: str  # e.g. "sunny", "light rain"


class City(BaseModel):
    city: str
    latitude: float
    longitude: float
