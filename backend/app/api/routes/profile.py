from fastapi import APIRouter, HTTPException

from app.api.deps import Db, UserId
from app.schemas.profile import ProfileResponse, ProfileUpdate
from app.services.profile import get_city, set_city
from app.services.weather import CityLookupFailed, find_city, get_weather

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileResponse)
def read_profile(db: Db, user_id: UserId):
    """The user's city and its current weather."""
    city = get_city(db, user_id)
    return ProfileResponse(city=city.city, weather=get_weather(city.latitude, city.longitude))


@router.put("", response_model=ProfileResponse)
def update_profile(body: ProfileUpdate, db: Db, user_id: UserId):
    """Change the city used for the weather."""
    try:
        city = find_city(body.city)
    except CityLookupFailed as error:
        raise HTTPException(503, "La recherche de ville est indisponible. Réessaie.") from error
    if city is None:
        raise HTTPException(404, f"Ville introuvable : {body.city}")
    set_city(db, user_id, city)
    return ProfileResponse(city=city.city, weather=get_weather(city.latitude, city.longitude))
