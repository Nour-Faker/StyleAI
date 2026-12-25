"""A local language model, run by Ollama, explains outfits and answers in the chat."""

import logging

import httpx

from app.core.config import get_settings
from app.core.french import FRENCH
from app.db.models import WardrobeItem
from app.schemas.chat import ChatTurn
from app.schemas.weather import Weather

logger = logging.getLogger(__name__)

# The first answer waits for the model to load into memory
TIMEOUT = httpx.Timeout(120.0, connect=3.0)
CONTEXT_TOKENS = 8192
MAX_REPLY_TOKENS = 500

# Everything the model reads is in French: small models mistranslate garment names otherwise
PERSONA = """Tu es StyleAI, styliste personnel, chaleureux et sûr de toi. Tu tutoies.

- Nomme chaque vêtement exactement comme dans la liste, avec sa couleur.
- Ne parle que des vêtements listés. N'invente ni vêtement, ni couleur, ni matière, ni détail.
- Donne des raisons concrètes : accord des couleurs, chaleur, pluie, occasion.
- Écris un français simple et correct, comme à un ami. Pas de grands mots, pas d'emoji.
- Texte simple, sans Markdown ni liste."""

OCCASIONS = {
    "casual": "tous les jours",
    "work": "travail",
    "date": "sortie ou rendez-vous",
    "formal": "cérémonie",
    "sport": "sport",
}


class StylistUnavailable(Exception):
    """Ollama is not running, or the model is not installed."""


def explain_outfit(items: list[WardrobeItem], weather: Weather | None, occasion: str) -> str:
    outfit = "\n".join(_describe(item) for item in items)
    prompt = f"""Occasion : {OCCASIONS.get(occasion, occasion)}
Météo : {_describe_weather(weather)}

Tenue :
{outfit}

Explique en 2 ou 3 phrases courtes pourquoi cette tenue convient aujourd'hui."""
    return _ask(PERSONA, [{"role": "user", "content": prompt}])


def chat(
    message: str, history: list[ChatTurn], wardrobe: list[WardrobeItem], weather: Weather | None
) -> str:
    clothes = "\n".join(_describe(item) for item in wardrobe) or "(vide)"
    system = f"""{PERSONA}
- Réponds en 2 à 4 phrases, dans la langue de la question.
- Ne propose que des vêtements de la garde-robe ci-dessous. Si la personne demande un vêtement
  qui n'y est pas, dis-le d'abord clairement, puis propose ce qu'elle a de plus proche.

Météo actuelle : {_describe_weather(weather)}

Garde-robe complète :
{clothes}"""
    turns = [turn.model_dump() for turn in history]
    return _ask(system, [*turns, {"role": "user", "content": message}])


def _describe(item: WardrobeItem) -> str:
    colors = " et ".join(_french(color["name"]) for color in (item.colors or [])[:2])
    name = f"- {_french(item.category)}"
    if colors:
        name += f", couleur {colors}"
    if item.brand:
        name += f", marque {item.brand}"
    if item.style_tags:
        name += f" (style {', '.join(_french(tag) for tag in item.style_tags)})"
    return name


def _describe_weather(weather: Weather | None) -> str:
    if weather is None:
        return "inconnue"
    return (
        f"{weather.temperature_c}° et {_french(weather.condition)}, "
        f"ressenti {weather.feels_like_c}°, {weather.rain_probability_pct}% de risque de pluie, "
        f"vent {weather.wind_kmh} km/h"
    )


def _french(value: str) -> str:
    return FRENCH.get(value, value)


def _ask(system: str, messages: list[dict]) -> str:
    settings = get_settings()
    try:
        response = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": [{"role": "system", "content": system}, *messages],
                "stream": False,
                "think": False,  # answers directly, which is much faster
                "options": {
                    "num_ctx": CONTEXT_TOKENS,
                    "num_predict": MAX_REPLY_TOKENS,
                    "temperature": 0.4,
                },
            },
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        text = response.json()["message"]["content"].replace("*", "").strip()
    except httpx.HTTPStatusError as error:
        # Ollama explains the problem in the body, e.g. "model not found"
        logger.error("Ollama refused the request: %s", error.response.text)
        raise StylistUnavailable(error.response.text) from error
    except (httpx.HTTPError, KeyError, ValueError) as error:
        logger.error("Ollama request failed: %s", error)
        raise StylistUnavailable(str(error)) from error
    if not text:
        raise StylistUnavailable("The model returned an empty answer")
    return text
