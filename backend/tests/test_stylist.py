import re
from pathlib import Path

import httpx
import pytest

from app.ai import stylist
from app.ai.colors import PALETTE
from app.core.catalog import CATEGORIES, STYLE_TAGS
from app.core.french import FRENCH
from app.db.models import WardrobeItem
from app.schemas.weather import Weather
from app.services.weather import CONDITIONS

LABELS_JS = Path(__file__).parents[2] / "frontend" / "lib" / "labels.js"
RAIN = Weather(
    temperature_c=12, feels_like_c=10, rain_probability_pct=80, wind_kmh=20, condition="rain"
)


@pytest.fixture
def ollama(monkeypatch):
    """Stands in for Ollama: keeps the request, answers with `reply`."""

    class Ollama:
        reply = "Parfait."
        request = None

        def post(self, url, json, timeout):
            self.request = json
            body = {"message": {"content": self.reply}}
            return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    fake = Ollama()
    monkeypatch.setattr(stylist.httpx, "post", fake.post)
    return fake


def item(category, *colors):
    return WardrobeItem(category=category, colors=[{"name": c} for c in colors], style_tags=[])


def test_outfit_is_described_in_french(ollama):
    stylist.explain_outfit([item("trousers", "navy")], RAIN, "work")
    prompt = ollama.request["messages"][-1]["content"]
    assert "Pantalon, couleur bleu marine" in prompt
    assert "travail" in prompt
    assert "de la pluie" in prompt
    assert "trousers" not in prompt


def test_chat_lists_the_wardrobe_in_french(ollama):
    stylist.chat("Quoi mettre ?", [], [item("boots", "brown")], None)
    system = ollama.request["messages"][0]["content"]
    assert "Bottines, couleur marron" in system
    assert "Météo actuelle : inconnue" in system


def test_markdown_stars_are_removed(ollama):
    ollama.reply = "Mets ton **jean** *noir*."
    assert stylist.chat("?", [], [], None) == "Mets ton jean noir."


def test_empty_answer_counts_as_unavailable(ollama):
    ollama.reply = "  "
    with pytest.raises(stylist.StylistUnavailable):
        stylist.chat("?", [], [], None)


def test_everything_the_app_stores_has_a_french_name():
    stored = {*CATEGORIES, *PALETTE, *STYLE_TAGS, *CONDITIONS.values()}
    assert set(FRENCH) == stored


def test_french_names_match_the_interface():
    source = LABELS_JS.read_text(encoding="utf-8")
    source = source[source.index("LABELS = {") : source.index("};")]
    pairs = re.findall(r"(?:'([^']+)'|(\w+)): '([^']*)'", source)
    assert {quoted or bare: text for quoted, bare, text in pairs} == FRENCH
