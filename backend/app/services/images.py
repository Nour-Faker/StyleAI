"""Validates and stores uploaded photos."""

import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from app.core.config import get_settings

ALLOWED_FORMATS = ("JPEG", "PNG", "WEBP")
MAX_SIDE = 1200


class InvalidImage(Exception):
    """The file is not a readable JPEG, PNG or WebP."""


def read_photo(data: bytes) -> Image.Image:
    """Decode a photo, upright, on a white background, at a reasonable size."""
    try:
        with Image.open(BytesIO(data), formats=ALLOWED_FORMATS) as source:
            image = ImageOps.exif_transpose(source).convert("RGBA")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise InvalidImage(str(error)) from error
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    background = Image.new("RGBA", image.size, "white")
    return Image.alpha_composite(background, image).convert("RGB")


def save_photo(image: Image.Image) -> str:
    """Save as a new JPEG, without the original metadata (GPS...). Returns its URL path."""
    folder = Path(get_settings().upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4()}.jpg"
    image.save(folder / name, quality=88)
    return f"/uploads/{name}"
