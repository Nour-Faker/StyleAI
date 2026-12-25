from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import UserProfile
from app.schemas.weather import City


def get_city(db: Session, user_id: str) -> City:
    profile = db.get(UserProfile, user_id)
    if profile:
        return City(city=profile.city, latitude=profile.latitude, longitude=profile.longitude)
    settings = get_settings()
    return City(
        city=settings.default_city,
        latitude=settings.default_latitude,
        longitude=settings.default_longitude,
    )


def set_city(db: Session, user_id: str, city: City) -> None:
    db.merge(UserProfile(user_id=user_id, **city.model_dump()))
    db.commit()
