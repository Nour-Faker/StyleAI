"""Today's outfit: reuse the current suggestion or make a new one, and record feedback."""

import logging
import threading

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.stylist import StylistUnavailable, explain_outfit
from app.core.time import start_of_local_day, utcnow
from app.db.models import OutfitRecommendation, WardrobeItem
from app.schemas.recommendation import Feedback, RecommendationResponse
from app.schemas.wardrobe import WardrobeItemResponse
from app.schemas.weather import Weather
from app.services.outfit_scorer import core_ids, missing_pieces, pick_outfit
from app.services.wardrobe import list_items

logger = logging.getLogger(__name__)

# Two simultaneous requests must not create two outfits (and run the model twice).
# Enough because the app runs as a single process.
_creating = threading.Lock()


class MissingPieces(Exception):
    """The wardrobe can't make an outfit yet."""

    def __init__(self, roles: list[str]):
        super().__init__(roles)
        self.roles = roles


class NoMoreOutfits(Exception):
    """Every combination has been skipped today."""


def outfit_of_the_day(
    db: Session, user_id: str, occasion: str, weather: Weather | None
) -> OutfitRecommendation:
    with _creating:
        return _find_or_create(db, user_id, occasion, weather)


def _find_or_create(
    db: Session, user_id: str, occasion: str, weather: Weather | None
) -> OutfitRecommendation:
    wardrobe = {item.id: item for item in list_items(db, user_id)}
    todays = db.scalars(
        select(OutfitRecommendation)
        .where(
            OutfitRecommendation.user_id == user_id,
            OutfitRecommendation.occasion == occasion,
            OutfitRecommendation.created_at >= start_of_local_day(),
        )
        .order_by(OutfitRecommendation.created_at.desc())
    ).all()

    skipped = set()
    for outfit in todays:
        if any(item_id not in wardrobe for item_id in outfit.item_ids):
            continue  # contains something deleted since
        if outfit.feedback != Feedback.skip:
            if outfit.style_explanation is None:  # the stylist was down when it was made
                clothes = [wardrobe[item_id] for item_id in outfit.item_ids]
                outfit.style_explanation = _explain(clothes, weather, occasion)
                db.commit()
            return outfit
        skipped.add(core_ids([wardrobe[item_id] for item_id in outfit.item_ids]))

    items = list(wardrobe.values())
    if missing := missing_pieces(items):
        raise MissingPieces(missing)
    picked = pick_outfit(items, weather, occasion, utcnow(), skipped)
    if picked is None:
        raise NoMoreOutfits

    outfit = OutfitRecommendation(
        user_id=user_id,
        occasion=occasion,
        item_ids=[item.id for item in picked.items],
        confidence_score=picked.score,
        context={"weather": weather.model_dump() if weather else None},
        style_explanation=_explain(picked.items, weather, occasion),
    )
    db.add(outfit)
    db.commit()
    return outfit


def _explain(items: list[WardrobeItem], weather: Weather | None, occasion: str) -> str | None:
    try:
        return explain_outfit(items, weather, occasion)
    except StylistUnavailable as error:
        logger.warning("Outfit has no explanation: %s", error)
        return None


def get_outfit(db: Session, user_id: str, outfit_id: str) -> OutfitRecommendation | None:
    outfit = db.get(OutfitRecommendation, outfit_id)
    return outfit if outfit and outfit.user_id == user_id else None


def record_feedback(db: Session, outfit: OutfitRecommendation, feedback: Feedback) -> None:
    """Save feedback. Once an outfit is marked as worn, it stays worn."""
    if outfit.feedback == Feedback.worn_today:
        return
    outfit.feedback = feedback
    outfit.feedback_at = utcnow()
    if feedback == Feedback.worn_today:
        for item in db.scalars(select(WardrobeItem).where(WardrobeItem.id.in_(outfit.item_ids))):
            item.times_worn = (item.times_worn or 0) + 1
            item.last_worn_at = utcnow()
    db.commit()


def history(db: Session, user_id: str, limit: int) -> list[OutfitRecommendation]:
    """Outfits the user liked or wore, newest first."""
    return list(
        db.scalars(
            select(OutfitRecommendation)
            .where(
                OutfitRecommendation.user_id == user_id,
                OutfitRecommendation.feedback.in_([Feedback.like, Feedback.worn_today]),
            )
            .order_by(OutfitRecommendation.created_at.desc())
            .limit(limit)
        )
    )


def to_responses(db: Session, outfits: list[OutfitRecommendation]) -> list[RecommendationResponse]:
    """Attach the clothes, including ones deleted since."""
    ids = {item_id for outfit in outfits for item_id in outfit.item_ids}
    items = {i.id: i for i in db.scalars(select(WardrobeItem).where(WardrobeItem.id.in_(ids)))}
    return [
        RecommendationResponse(
            id=outfit.id,
            occasion=outfit.occasion,
            items=[
                WardrobeItemResponse.model_validate(items[i]) for i in outfit.item_ids if i in items
            ],
            score=outfit.confidence_score,
            weather=(outfit.context or {}).get("weather"),
            explanation=outfit.style_explanation,
            feedback=outfit.feedback,
            created_at=outfit.created_at,
        )
        for outfit in outfits
    ]
