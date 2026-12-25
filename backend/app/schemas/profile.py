from pydantic import BaseModel, Field

from app.schemas.weather import Weather


class ProfileUpdate(BaseModel):
    city: str = Field(min_length=2, max_length=100)


class ProfileResponse(BaseModel):
    city: str
    weather: Weather | None  # None when the weather service can't be reached
