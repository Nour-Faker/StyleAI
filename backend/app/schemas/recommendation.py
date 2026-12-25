from enum import StrEnum
from typing import Literal

from pydantic import BaseModel

from app.schemas.common import UtcDatetime
from app.schemas.wardrobe import WardrobeItemResponse
from app.schemas.weather import Weather
from app.services.outfit_scorer import OCCASIONS

Occasion = Literal[tuple(OCCASIONS)]


class Feedback(StrEnum):
    like = "like"
    skip = "skip"
    worn_today = "worn_today"


class FeedbackRequest(BaseModel):
    feedback: Feedback


class RecommendationResponse(BaseModel):
    id: str
    occasion: str
    items: list[WardrobeItemResponse]
    score: float
    weather: Weather | None
    explanation: str | None  # None when the local model can't be reached
    feedback: Feedback | None
    created_at: UtcDatetime
