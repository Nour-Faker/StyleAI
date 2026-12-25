from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.api.deps import Db, UserId
from app.schemas.recommendation import FeedbackRequest, Occasion, RecommendationResponse
from app.services import recommendations as service
from app.services.profile import get_city
from app.services.weather import get_weather

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

ROLE_LABELS = {"top": "un haut", "bottom": "un bas", "footwear": "des chaussures"}


@router.get("/today", response_model=RecommendationResponse)
def todays_outfit(db: Db, user_id: UserId, occasion: Occasion = "casual"):
    """Today's outfit for an occasion.

    Returns the same outfit all day until it is skipped. Answers 409 when the wardrobe is
    missing something, or when every combination has been skipped.
    """
    city = get_city(db, user_id)
    weather = get_weather(city.latitude, city.longitude)
    try:
        outfit = service.outfit_of_the_day(db, user_id, occasion, weather)
    except service.MissingPieces as error:
        needed = " et ".join(ROLE_LABELS[role] for role in error.roles)
        raise HTTPException(409, f"Pour composer une tenue, il te manque {needed}.") from error
    except service.NoMoreOutfits as error:
        raise HTTPException(
            409, "Tu as vu toutes les tenues possibles pour aujourd'hui."
        ) from error
    return service.to_responses(db, [outfit])[0]


@router.get("/history", response_model=list[RecommendationResponse])
def outfit_history(db: Db, user_id: UserId, limit: Annotated[int, Query(ge=1, le=100)] = 12):
    """Outfits you liked or wore, newest first."""
    return service.to_responses(db, service.history(db, user_id, limit))


@router.post("/{outfit_id}/feedback", response_model=RecommendationResponse)
def give_feedback(outfit_id: str, body: FeedbackRequest, db: Db, user_id: UserId):
    """Like, skip, or mark as worn. Skipping makes `/today` suggest another outfit."""
    outfit = service.get_outfit(db, user_id, outfit_id)
    if outfit is None:
        raise HTTPException(404, "Tenue introuvable.")
    service.record_feedback(db, outfit, body.feedback)
    return service.to_responses(db, [outfit])[0]
