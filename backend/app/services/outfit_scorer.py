"""Picks the best outfit from a wardrobe with explicit rules.

An outfit is top + bottom + shoes, or a one-piece (dress, suit...) + shoes, plus a layer
when it is cold or wet. Its score combines weather, occasion and color harmony, minus a
penalty for clothes worn in the last few days.
"""

from datetime import datetime
from itertools import combinations, product
from typing import NamedTuple

from app.ai.colors import harmony
from app.core.catalog import role_of
from app.db.models import WardrobeItem
from app.schemas.weather import Weather

# Formality range that suits each occasion
OCCASIONS = {
    "casual": (0.0, 0.45),
    "work": (0.4, 0.75),
    "date": (0.35, 0.7),
    "formal": (0.65, 1.0),
    "sport": (0.0, 0.25),
}

WEATHER_WEIGHT, OCCASION_WEIGHT, COLOR_WEIGHT = 0.40, 0.35, 0.25
RECENT_WEAR_PENALTY = 0.30
RECENT_WEAR_DAYS = 7
LAYER_BELOW_C = 15
RAIN_LIKELY_PCT = 50

# Keeps large wardrobes fast: only the best pieces of each role are combined
MAX_PER_ROLE = 20


class Outfit(NamedTuple):
    items: list[WardrobeItem]
    score: float


def missing_pieces(wardrobe: list[WardrobeItem]) -> list[str]:
    """Roles still needed before any outfit is possible."""
    roles = {role_of(item.category) for item in wardrobe}
    missing = [] if "full_outfit" in roles else [r for r in ("top", "bottom") if r not in roles]
    if "footwear" not in roles:
        missing.append("footwear")
    return missing


def pick_outfit(
    wardrobe: list[WardrobeItem],
    weather: Weather | None,
    occasion: str,
    now: datetime,
    excluded: set[frozenset[str]] = frozenset(),
) -> Outfit | None:
    """Best outfit whose item ids are not in `excluded`, or None if there is none left.

    The optional layer is ignored when comparing with `excluded`: the same clothes with
    another coat would not feel like a new outfit.
    """

    def fit(item: WardrobeItem) -> float:
        return _item_score(item, weather, occasion, now)

    by_role: dict[str, list[WardrobeItem]] = {}
    for item in wardrobe:
        by_role.setdefault(role_of(item.category), []).append(item)

    def best(role: str) -> list[WardrobeItem]:
        items = by_role.get(role, [])
        # Trimming would hide valid combinations once some have been skipped
        return items if excluded else sorted(items, key=fit, reverse=True)[:MAX_PER_ROLE]

    candidates = [
        *product(best("top"), best("bottom"), best("footwear")),
        *product(best("full_outfit"), best("footwear")),
    ]
    candidates = [c for c in candidates if frozenset(i.id for i in c) not in excluded]
    if not candidates:
        return None

    def score(items: tuple[WardrobeItem, ...]) -> float:
        pairs = list(combinations([_main_color(i) for i in items], 2))
        colors = sum(harmony(a, b) for a, b in pairs) / len(pairs)
        return sum(fit(i) for i in items) / len(items) + COLOR_WEIGHT * colors

    chosen = max(candidates, key=score)
    layers = by_role.get("outerwear", [])
    if layers and _needs_layer(weather):
        chosen = max(((*chosen, layer) for layer in layers), key=score)
    return Outfit(list(chosen), round(max(score(chosen), 0.0), 3))


def core_ids(items: list[WardrobeItem]) -> frozenset[str]:
    """Ids that identify an outfit, leaving out the optional layer."""
    return frozenset(i.id for i in items if role_of(i.category) != "outerwear")


def _main_color(item: WardrobeItem) -> dict | None:
    return item.colors[0] if item.colors else None


def _needs_layer(weather: Weather | None) -> bool:
    return weather is not None and (
        weather.feels_like_c < LAYER_BELOW_C or weather.rain_probability_pct > RAIN_LIKELY_PCT
    )


def _item_score(item: WardrobeItem, weather: Weather | None, occasion: str, now: datetime) -> float:
    return (
        WEATHER_WEIGHT * _weather_fit(item, weather)
        + OCCASION_WEIGHT * _occasion_fit(item, occasion)
        - RECENT_WEAR_PENALTY * _recently_worn(item, now)
    )


def _weather_fit(item: WardrobeItem, weather: Weather | None) -> float:
    if weather is None:
        return 1.0
    warmth = 0.5 if item.warmth_score is None else item.warmth_score
    temperature = weather.feels_like_c
    if temperature < 5:
        fit = warmth
    elif temperature < 15:
        fit = 0.4 + 0.6 * warmth
    elif temperature < 22:
        fit = 1.0
    elif temperature < 28:
        fit = 1.0 - 0.4 * warmth
    else:
        fit = 1.0 - 0.7 * warmth
    if item.category == "sandals" and weather.rain_probability_pct > RAIN_LIKELY_PCT:
        fit *= 0.3
    return fit


def _occasion_fit(item: WardrobeItem, occasion: str) -> float:
    low, high = OCCASIONS[occasion]
    formality = 0.5 if item.formality_score is None else item.formality_score
    distance = max(low - formality, formality - high, 0.0)
    return max(0.0, 1.0 - 2 * distance)


def _recently_worn(item: WardrobeItem, now: datetime) -> float:
    """1 if just worn, fading to 0 after a week. Shoes and layers are fine to repeat."""
    if item.last_worn_at is None or role_of(item.category) in ("footwear", "outerwear"):
        return 0.0
    days = (now - item.last_worn_at).total_seconds() / 86400
    return min(1.0, max(0.0, 1 - days / RECENT_WEAR_DAYS))
