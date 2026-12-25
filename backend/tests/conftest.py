import os
import tempfile
from pathlib import Path

# Set before the app is imported, so tests never touch real data or call the language model
_tmp = Path(tempfile.mkdtemp(prefix="styleai-tests-"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_tmp / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_tmp / "uploads")

import httpx  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.ai import stylist  # noqa: E402
from app.api.deps import get_current_user_id  # noqa: E402
from app.api.routes import chat, profile, recommendations  # noqa: E402
from app.db.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.schemas.weather import Weather  # noqa: E402
from app.services.wardrobe import add_item  # noqa: E402

MILD = Weather(
    temperature_c=18, feels_like_c=18, rain_probability_pct=0, wind_kmh=5, condition="sunny"
)


@pytest.fixture
def db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        yield session


@pytest.fixture
def client(db, monkeypatch):
    """API client with an empty database, fixed mild weather, and Ollama not running."""

    def refuse_connection(*_, **__):
        raise httpx.ConnectError("Ollama is not running")

    monkeypatch.setattr(stylist.httpx, "post", refuse_connection)
    for module in (chat, profile, recommendations):
        monkeypatch.setattr(module, "get_weather", lambda *_: MILD)
    # Not used as a context manager, so startup does not load the model
    return TestClient(app)


@pytest.fixture
def add(db):
    """Add a garment to the wardrobe: add("jeans", "navy")."""
    from app.ai.colors import PALETTE

    def _add(category: str, color: str = "white"):
        colors = [{"hex": PALETTE[color], "name": color, "pct": 100.0}]
        return add_item(db, get_current_user_id(), category, colors, ["casual"], "/uploads/x.jpg")

    return _add
