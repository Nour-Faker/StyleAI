from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.ai.colors import PALETTE
from app.core.catalog import CATEGORIES, STYLE_TAGS
from app.schemas.common import UtcDatetime

CategoryName = Literal[tuple(CATEGORIES)]
StyleTag = Literal[tuple(STYLE_TAGS)]
ColorName = Literal[tuple(PALETTE)]


class ColorInfo(BaseModel):
    hex: str
    name: str
    pct: float


class WardrobeItemUpdate(BaseModel):
    """Corrections to an item. Fields left out are not changed."""

    model_config = ConfigDict(extra="forbid")

    category: CategoryName | None = None
    color: ColorName | None = None  # replaces the detected colors
    style_tags: list[StyleTag] | None = Field(default=None, max_length=len(STYLE_TAGS))
    brand: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None, max_length=500)


class WardrobeItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    category: str
    colors: list[ColorInfo]
    style_tags: list[str]
    season: list[str]
    image_url: str
    brand: str | None
    notes: str | None
    times_worn: int
    last_worn_at: UtcDatetime | None
    created_at: UtcDatetime | None

    @field_validator("colors", "style_tags", "season", mode="before")
    @classmethod
    def _none_is_empty(cls, value):
        return value or []

    @field_validator("times_worn", mode="before")
    @classmethod
    def _none_is_zero(cls, value):
        return value or 0


class WardrobeUploadResponse(BaseModel):
    item: WardrobeItemResponse
    confidence: float  # 0 to 1, how sure the model is about the category


class ColorOption(BaseModel):
    name: str
    hex: str


class WardrobeOptions(BaseModel):
    """Values accepted when correcting an item."""

    categories: list[str]
    colors: list[ColorOption]
    style_tags: list[str]
