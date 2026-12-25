import uuid
from datetime import datetime

from sqlalchemy import JSON, Index, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.time import utcnow
from app.db.database import Base


def _new_id() -> str:
    return str(uuid.uuid4())


class WardrobeItem(Base):
    __tablename__ = "wardrobe_items"

    id: Mapped[str] = mapped_column(primary_key=True, default=_new_id)
    user_id: Mapped[str] = mapped_column(index=True)
    category: Mapped[str | None]
    colors: Mapped[list | None] = mapped_column(JSON)  # [{hex, name, pct}], main color first
    style_tags: Mapped[list | None] = mapped_column(JSON)
    season: Mapped[list | None] = mapped_column(JSON)
    formality_score: Mapped[float | None] = mapped_column(default=0.5)
    warmth_score: Mapped[float | None] = mapped_column(default=0.5)
    image_url: Mapped[str | None]
    brand: Mapped[str | None]
    notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool | None] = mapped_column(default=True)  # False once deleted
    times_worn: Mapped[int | None] = mapped_column(default=0)
    last_worn_at: Mapped[datetime | None]
    created_at: Mapped[datetime | None] = mapped_column(default=utcnow)


class OutfitRecommendation(Base):
    __tablename__ = "outfit_recommendations"
    __table_args__ = (Index("ix_outfit_recommendations_user_created", "user_id", "created_at"),)

    id: Mapped[str] = mapped_column(primary_key=True, default=_new_id)
    user_id: Mapped[str]
    occasion: Mapped[str | None]
    item_ids: Mapped[list | None] = mapped_column(JSON)
    confidence_score: Mapped[float | None]
    context: Mapped[dict | None] = mapped_column(JSON)  # weather at the time
    style_explanation: Mapped[str | None]
    feedback: Mapped[str | None]
    feedback_at: Mapped[datetime | None]
    created_at: Mapped[datetime | None] = mapped_column(default=utcnow)


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[str] = mapped_column(primary_key=True)
    city: Mapped[str]
    latitude: Mapped[float]
    longitude: Mapped[float]
