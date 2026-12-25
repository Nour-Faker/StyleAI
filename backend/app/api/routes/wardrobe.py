from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.ai.colors import PALETTE, extract_colors
from app.ai.tagger import TaggerUnavailable, fashion_tagger
from app.api.deps import Db, UserId
from app.core.catalog import CATEGORIES, STYLE_TAGS
from app.core.config import get_settings
from app.db.models import WardrobeItem
from app.schemas.wardrobe import (
    ColorOption,
    WardrobeItemResponse,
    WardrobeItemUpdate,
    WardrobeOptions,
    WardrobeUploadResponse,
)
from app.services import wardrobe as service
from app.services.images import InvalidImage, read_photo, save_photo

router = APIRouter(prefix="/wardrobe", tags=["wardrobe"])


def find_item(item_id: str, db: Db, user_id: UserId) -> WardrobeItem:
    item = service.get_item(db, user_id, item_id)
    if item is None:
        raise HTTPException(404, "Vêtement introuvable.")
    return item


Item = Annotated[WardrobeItem, Depends(find_item)]


@router.post("/upload", response_model=WardrobeUploadResponse, status_code=201)
def upload_item(file: UploadFile, db: Db, user_id: UserId):
    """Add a garment from a photo. Its category, style and colors are detected."""
    limit_mb = get_settings().max_upload_size_mb
    data = file.file.read(limit_mb * 1024 * 1024 + 1)
    if len(data) > limit_mb * 1024 * 1024:
        raise HTTPException(413, f"Photo trop lourde ({limit_mb} Mo maximum).")
    try:
        photo = read_photo(data)
    except InvalidImage as error:
        raise HTTPException(415, "Photo illisible. Utilise un JPG, PNG ou WebP.") from error
    try:
        tags = fashion_tagger.tag(photo)
    except TaggerUnavailable as error:
        raise HTTPException(
            503, "Le modèle d'analyse n'a pas pu être chargé. Vérifie ta connexion et réessaie."
        ) from error

    item = service.add_item(
        db,
        user_id,
        category=tags.category,
        colors=extract_colors(photo),
        style_tags=tags.style_tags,
        image_url=save_photo(photo),
    )
    return WardrobeUploadResponse(
        item=WardrobeItemResponse.model_validate(item), confidence=round(tags.confidence, 3)
    )


@router.get("", response_model=list[WardrobeItemResponse])
def list_wardrobe(db: Db, user_id: UserId):
    return service.list_items(db, user_id)


@router.get("/options", response_model=WardrobeOptions)
def wardrobe_options():
    """Categories, colors and style tags accepted by `PATCH /wardrobe/{item_id}`."""
    return WardrobeOptions(
        categories=list(CATEGORIES),
        colors=[ColorOption(name=name, hex=value) for name, value in PALETTE.items()],
        style_tags=STYLE_TAGS,
    )


@router.get("/{item_id}", response_model=WardrobeItemResponse)
def read_item(item: Item):
    return item


@router.patch("/{item_id}", response_model=WardrobeItemResponse)
def update_item(body: WardrobeItemUpdate, item: Item, db: Db):
    """Correct an item. Changing the category also updates its warmth, formality and season."""
    return service.update_item(db, item, body)


@router.delete("/{item_id}", status_code=204)
def delete_item(item: Item, db: Db):
    service.remove_item(db, item)
