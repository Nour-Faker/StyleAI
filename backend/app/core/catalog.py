"""What StyleAI knows about clothes: categories, their role in an outfit, and style tags."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    role: str  # top, bottom, footwear, outerwear, full_outfit or accessory
    formality: float  # 0 = very relaxed, 1 = black tie
    warmth: float  # 0 = no warmth, 1 = deep winter


CATEGORIES: dict[str, Category] = {
    "t-shirt": Category("top", 0.10, 0.10),
    "tank top": Category("top", 0.05, 0.00),
    "dress shirt": Category("top", 0.80, 0.30),
    "blouse": Category("top", 0.50, 0.20),
    "sweater": Category("top", 0.40, 0.60),
    "hoodie": Category("top", 0.10, 0.55),
    "jacket": Category("outerwear", 0.50, 0.60),
    "coat": Category("outerwear", 0.60, 0.85),
    "blazer": Category("outerwear", 0.75, 0.50),
    "vest": Category("outerwear", 0.50, 0.50),
    "jeans": Category("bottom", 0.30, 0.40),
    "trousers": Category("bottom", 0.65, 0.50),
    "shorts": Category("bottom", 0.10, 0.05),
    "skirt": Category("bottom", 0.50, 0.15),
    "leggings": Category("bottom", 0.10, 0.40),
    "joggers": Category("bottom", 0.10, 0.45),
    "sneakers": Category("footwear", 0.20, 0.30),
    "boots": Category("footwear", 0.50, 0.65),
    "loafers": Category("footwear", 0.50, 0.35),
    "heels": Category("footwear", 0.75, 0.25),
    "sandals": Category("footwear", 0.15, 0.05),
    "flats": Category("footwear", 0.40, 0.20),
    "dress": Category("full_outfit", 0.60, 0.20),
    "jumpsuit": Category("full_outfit", 0.50, 0.40),
    "suit": Category("full_outfit", 0.95, 0.55),
    "scarf": Category("accessory", 0.30, 0.70),
    "hat": Category("accessory", 0.20, 0.50),
    "belt": Category("accessory", 0.40, 0.00),
    "bag": Category("accessory", 0.40, 0.00),
    "sunglasses": Category("accessory", 0.20, 0.00),
    "watch": Category("accessory", 0.50, 0.00),
    "jewelry": Category("accessory", 0.50, 0.00),
}

STYLE_TAGS = [
    "casual", "formal", "smart casual", "streetwear", "athleisure",
    "minimalist", "bohemian", "preppy", "vintage", "elegant",
    "sporty", "business", "romantic", "edgy",
]  # fmt: skip


def role_of(category: str | None) -> str:
    entry = CATEGORIES.get(category or "")
    return entry.role if entry else "other"


def seasons_for(category: str) -> list[str]:
    """Seasons a category suits, derived from how warm it is."""
    if role_of(category) == "accessory" and category != "scarf":
        return ["spring", "summer", "fall", "winter"]
    warmth = CATEGORIES[category].warmth
    if warmth <= 0.1:
        return ["spring", "summer"]
    if warmth < 0.3:
        return ["spring", "summer", "fall"]
    if warmth <= 0.5:
        return ["spring", "summer", "fall", "winter"]
    return ["fall", "winter"]
