from PIL import Image

from app.core.config import get_settings
from app.services.images import save_photo


def test_first_photo_creates_the_folder(monkeypatch, tmp_path):
    folder = tmp_path / "new" / "uploads"
    monkeypatch.setattr(get_settings(), "upload_dir", str(folder))
    url = save_photo(Image.new("RGB", (10, 10)))
    assert (folder / url.removeprefix("/uploads/")).exists()
