"""Fill an empty wardrobe with drawn clothes, to try the app without your own photos.

Point it at a separate database so demo clothes never mix with yours; see the README.
"""

import sys

from PIL import Image, ImageDraw

from app.ai.colors import extract_colors
from app.api.deps import get_current_user_id
from app.core.config import get_settings
from app.db.database import SessionLocal
from app.services.images import save_photo
from app.services.wardrobe import add_item, list_items

BACKDROP = "#E9ECED"
SIZE = 1000

TEE = [(350, 200), (430, 235), (570, 235), (650, 200), (840, 330), (760, 450), (690, 405),
       (690, 830), (310, 830), (310, 405), (240, 450), (160, 330)]  # fmt: skip
LONG_SLEEVE = [(350, 180), (430, 215), (570, 215), (650, 180), (780, 270), (870, 760), (765, 785),
               (695, 440), (700, 840), (300, 840), (305, 440), (235, 785), (130, 760),
               (220, 270)]  # fmt: skip
COAT = [(350, 110), (650, 110), (780, 190), (860, 680), (765, 700), (705, 380), (740, 920),
        (260, 920), (295, 380), (235, 700), (140, 680), (220, 190)]  # fmt: skip
PANTS = [(340, 110), (660, 110), (730, 920), (560, 920), (500, 340), (440, 920), (270, 920)]
SHOE = [(130, 420), (300, 400), (430, 500), (640, 570), (850, 620), (880, 700), (130, 700)]
BOOT = [(280, 180), (540, 180), (550, 520), (800, 610), (840, 740), (280, 740)]


def draw(shape: list[tuple[int, int]], color: str, trim: str | None = None) -> Image.Image:
    image = Image.new("RGB", (SIZE, SIZE), BACKDROP)
    pen = ImageDraw.Draw(image)
    pen.polygon(shape, fill=color)
    pen.line([*shape, *shape[:2]], fill=color, width=26, joint="curve")  # rounds the corners
    if shape in (SHOE, BOOT):  # sole
        left, right = min(x for x, _ in shape), max(x for x, _ in shape)
        bottom = max(y for _, y in shape)
        pen.rounded_rectangle((left - 15, bottom - 5, right + 15, bottom + 45), 20, fill=trim)
    elif shape is COAT:  # opening and buttons
        pen.line([(500, 120), (500, 925)], fill=trim, width=6)
        for y in (330, 470, 610):
            pen.ellipse((525, y, 555, y + 30), fill=trim)
    elif shape is PANTS:  # waistband
        pen.line([(335, 165), (665, 165)], fill=trim, width=6)
    else:  # collar
        pen.arc((405, 130, 595, 290), 15, 165, fill=trim, width=14)
    return image


CLOTHES = [
    ("t-shirt", TEE, "#F7F7F5", "#CFD3D4", ["minimalist", "casual"]),
    ("t-shirt", TEE, "#2B4A7F", "#1D3359", ["casual", "sporty"]),
    ("sweater", LONG_SLEEVE, "#6B1F33", "#4E1424", ["preppy", "casual"]),
    ("sweater", LONG_SLEEVE, "#A3B395", "#7F9071", ["minimalist", "casual"]),
    ("dress shirt", LONG_SLEEVE, "#A9CBE8", "#7FA7C8", ["business", "smart casual"]),
    ("jeans", PANTS, "#34466B", "#22304D", ["casual", "streetwear"]),
    ("trousers", PANTS, "#46484B", "#2E3032", ["business", "smart casual"]),
    ("trousers", PANTS, "#C29F78", "#9C7C58", ["smart casual", "preppy"]),
    ("sneakers", SHOE, "#FBFBFA", "#BFC4C6", ["casual", "sporty"]),
    ("boots", BOOT, "#6A4630", "#2B1D14", ["casual", "vintage"]),
    ("loafers", SHOE, "#1D1D20", "#48392E", ["elegant", "business"]),
    ("coat", COAT, "#B5874F", "#7F5C31", ["elegant", "smart casual"]),
    ("jacket", COAT, "#6E6B35", "#4B4922", ["casual", "streetwear"]),
]


def main() -> None:
    print(f"Database: {get_settings().database_url}")
    user_id = get_current_user_id()
    with SessionLocal() as db:
        if list_items(db, user_id):
            sys.exit("This wardrobe already has clothes. Nothing was added.")
        for category, shape, color, trim, style_tags in CLOTHES:
            image = draw(shape, color, trim)
            add_item(db, user_id, category, extract_colors(image), style_tags, save_photo(image))
    print(f"Added {len(CLOTHES)} demo clothes.")


if __name__ == "__main__":
    main()
