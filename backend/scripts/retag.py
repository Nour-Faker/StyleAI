"""Run detection again on every photo in the wardrobe: `uv run python -m scripts.retag`.

Useful after changing the detection code. Replaces categories, styles and colors, including
ones you corrected by hand.
"""

from pathlib import Path

from PIL import Image

from app.ai.colors import extract_colors
from app.ai.tagger import fashion_tagger
from app.api.deps import get_current_user_id
from app.core.config import get_settings
from app.db.database import SessionLocal
from app.schemas.wardrobe import WardrobeItemUpdate
from app.services.wardrobe import list_items, update_item


def main() -> None:
    uploads = Path(get_settings().upload_dir)
    with SessionLocal() as db:
        for item in list_items(db, get_current_user_id()):
            path = uploads / Path(item.image_url).name
            if not path.exists():
                print(f"{item.id}: photo missing, skipped")
                continue
            with Image.open(path) as source:
                photo = source.convert("RGB")
            tags = fashion_tagger.tag(photo)
            item.colors = extract_colors(photo)
            update_item(
                db, item, WardrobeItemUpdate(category=tags.category, style_tags=tags.style_tags)
            )
            colors = ", ".join(color["name"] for color in item.colors)
            print(f"{item.id}: {item.category} ({colors}; {', '.join(item.style_tags)})")


if __name__ == "__main__":
    main()
