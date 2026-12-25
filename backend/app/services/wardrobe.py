from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.colors import PALETTE
from app.core.catalog import CATEGORIES, seasons_for
from app.db.models import WardrobeItem
from app.schemas.wardrobe import WardrobeItemUpdate


def list_items(db: Session, user_id: str) -> list[WardrobeItem]:
    """Items currently in the wardrobe, newest first."""
    return list(
        db.scalars(
            select(WardrobeItem)
            .where(WardrobeItem.user_id == user_id, WardrobeItem.is_active.is_(True))
            .order_by(WardrobeItem.created_at.desc())
        )
    )


def get_item(db: Session, user_id: str, item_id: str) -> WardrobeItem | None:
    item = db.get(WardrobeItem, item_id)
    return item if item and item.user_id == user_id and item.is_active else None


def add_item(
    db: Session,
    user_id: str,
    category: str,
    colors: list[dict],
    style_tags: list[str],
    image_url: str,
) -> WardrobeItem:
    item = WardrobeItem(user_id=user_id, colors=colors, style_tags=style_tags, image_url=image_url)
    _set_category(item, category)
    db.add(item)
    db.commit()
    return item


def update_item(db: Session, item: WardrobeItem, changes: WardrobeItemUpdate) -> WardrobeItem:
    values = changes.model_dump(exclude_unset=True)
    if category := values.pop("category", None):
        _set_category(item, category)
    if color := values.pop("color", None):
        item.colors = [{"hex": PALETTE[color], "name": color, "pct": 100.0}]
    for field, value in values.items():
        setattr(item, field, value)
    db.commit()
    return item


def remove_item(db: Session, item: WardrobeItem) -> None:
    """Hide the item. The row and photo stay so past outfits can still be shown."""
    item.is_active = False
    db.commit()


def _set_category(item: WardrobeItem, category: str) -> None:
    item.category = category
    item.formality_score = CATEGORIES[category].formality
    item.warmth_score = CATEGORIES[category].warmth
    item.season = seasons_for(category)
