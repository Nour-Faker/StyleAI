from datetime import datetime, timedelta

import pytest

from app.ai.colors import PALETTE
from app.core.catalog import CATEGORIES
from app.db.models import WardrobeItem
from app.schemas.weather import Weather
from app.services.outfit_scorer import core_ids, missing_pieces, pick_outfit

NOW = datetime(2026, 1, 15, 8)


def item(category, color="white", worn_days_ago=None):
    return WardrobeItem(
        id=f"{color} {category}",
        category=category,
        colors=[{"hex": PALETTE[color], "name": color, "pct": 100.0}],
        formality_score=CATEGORIES[category].formality,
        warmth_score=CATEGORIES[category].warmth,
        last_worn_at=None if worn_days_ago is None else NOW - timedelta(days=worn_days_ago),
    )


def weather(feels_like=18, rain=0):
    return Weather(
        temperature_c=feels_like,
        feels_like_c=feels_like,
        rain_probability_pct=rain,
        wind_kmh=5,
        condition="cloudy",
    )


def pick(clothes, feels_like=18, rain=0, occasion="casual", **kwargs):
    outfit = pick_outfit(clothes, weather(feels_like, rain), occasion, NOW, **kwargs)
    return outfit and {i.category for i in outfit.items}


BASICS = [item("t-shirt"), item("jeans"), item("sneakers")]


@pytest.mark.parametrize(
    ("categories", "expected"),
    [
        ([], ["top", "bottom", "footwear"]),
        (["t-shirt", "sneakers"], ["bottom"]),
        (["dress"], ["footwear"]),
        (["dress", "heels"], []),
        (["t-shirt", "jeans", "sneakers"], []),
    ],
)
def test_missing_pieces(categories, expected):
    assert missing_pieces([item(c) for c in categories]) == expected


def test_warm_clothes_when_cold_light_clothes_when_hot():
    clothes = [*BASICS, item("sweater"), item("shorts")]
    assert pick(clothes, feels_like=2) == {"sweater", "jeans", "sneakers"}
    assert pick(clothes, feels_like=32) == {"t-shirt", "shorts", "sneakers"}


def test_layer_only_when_cold_or_wet():
    clothes = [*BASICS, item("coat")]
    assert "coat" in pick(clothes, feels_like=8)
    assert "coat" in pick(clothes, feels_like=18, rain=80)
    assert "coat" not in pick(clothes, feels_like=18)


def test_occasion_changes_formality():
    clothes = [*BASICS, item("dress shirt"), item("trousers"), item("loafers")]
    assert pick(clothes, occasion="casual") == {"t-shirt", "jeans", "sneakers"}
    assert pick(clothes, occasion="formal") == {"dress shirt", "trousers", "loafers"}


def test_no_sandals_in_the_rain():
    assert "sneakers" in pick([*BASICS, item("sandals")], rain=90)


def test_clashing_colors_lose():
    clothes = [item("t-shirt", "red"), item("t-shirt", "green"), item("skirt", "coral"), BASICS[2]]
    outfit = pick_outfit(clothes, weather(), "casual", NOW)
    assert "red t-shirt" in {i.id for i in outfit.items}


def test_recently_worn_clothes_rest():
    worn, fresh = item("t-shirt", "black", worn_days_ago=1), item("t-shirt", "white")
    outfit = pick_outfit([worn, fresh, *BASICS[1:]], weather(), "casual", NOW)
    assert fresh in outfit.items
    # ...but are still used when nothing else is available
    assert pick([worn, *BASICS[1:]]) == {"t-shirt", "jeans", "sneakers"}


def test_excluded_outfits_are_not_suggested_again():
    clothes = [*BASICS, item("sweater")]
    first = pick_outfit(clothes, weather(), "casual", NOW)
    second = pick_outfit(clothes, weather(), "casual", NOW, {core_ids(first.items)})
    assert core_ids(first.items) != core_ids(second.items)
    both = {core_ids(first.items), core_ids(second.items)}
    assert pick_outfit(clothes, weather(), "casual", NOW, both) is None


def test_works_without_weather():
    assert pick_outfit(BASICS, None, "casual", NOW) is not None
