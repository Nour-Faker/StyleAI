from fastapi import APIRouter, HTTPException

from app.ai import stylist
from app.api.deps import Db, UserId
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.profile import get_city
from app.services.wardrobe import list_items
from app.services.weather import get_weather

router = APIRouter(prefix="/chat", tags=["chat"])

MAX_TURNS = 20
EMPTY_WARDROBE = (
    "Ta garde-robe est encore vide. Ajoute quelques vêtements en photo, et je te dirai quoi mettre."
)


@router.post("", response_model=ChatResponse)
def chat(body: ChatRequest, db: Db, user_id: UserId):
    """Ask the stylist. The server keeps no conversation: send `history` each time."""
    wardrobe = list_items(db, user_id)
    if not wardrobe:  # the model would invent clothes
        return ChatResponse(reply=EMPTY_WARDROBE)
    city = get_city(db, user_id)
    try:
        reply = stylist.chat(
            message=body.message,
            history=body.history[-MAX_TURNS:],
            wardrobe=wardrobe,
            weather=get_weather(city.latitude, city.longitude),
        )
    except stylist.StylistUnavailable as error:
        raise HTTPException(
            503, "Le styliste est indisponible. Vérifie qu'Ollama est lancé, puis réessaie."
        ) from error
    return ChatResponse(reply=reply)
