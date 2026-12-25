import pytest
from PIL import Image, ImageDraw

from app.ai.colors import PALETTE, color_name, extract_colors, harmony


def garment(color: str, backdrop: str = "#E9ECED") -> Image.Image:
    image = Image.new("RGB", (300, 300), backdrop)
    ImageDraw.Draw(image).rectangle((60, 60, 240, 240), fill=color)
    return image


@pytest.mark.parametrize("name", PALETTE)
def test_every_palette_color_gets_its_own_name(name):
    value = PALETTE[name]
    assert color_name(tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))) == name


@pytest.mark.parametrize(
    ("rgb", "expected"),
    # Pixels from a real photo that used to be called "purple" and "lavender"
    [
        ((51, 51, 52), {"black", "charcoal"}),
        ((145, 146, 148), {"gray"}),
        ((231, 231, 239), {"white"}),
    ],
)
def test_grays_are_not_given_a_tint(rgb, expected):
    assert color_name(rgb) in expected


def test_backdrop_is_ignored():
    assert [c["name"] for c in extract_colors(garment("#CC2B30"))] == ["red"]


def test_white_garment_on_pale_backdrop():
    assert extract_colors(garment("#FFFFFF"))[0]["name"] == "white"


def test_shares_reflect_area():
    image = garment("#CC2B30")
    ImageDraw.Draw(image).rectangle((60, 60, 240, 105), fill="#1A1A1C")  # top quarter
    red, black = extract_colors(image)
    assert (red["name"], black["name"]) == ("red", "black")
    assert red["pct"] == pytest.approx(75, abs=4)
    assert black["pct"] == pytest.approx(25, abs=4)


def test_garment_filling_the_whole_photo():
    assert extract_colors(Image.new("RGB", (50, 50), "#2F8A46"))[0]["name"] == "green"


def named(name):
    return {"name": name, "hex": PALETTE[name]}


def test_harmony():
    assert harmony(named("black"), named("red")) == 1.0
    assert harmony(None, named("red")) == 1.0
    assert harmony(named("red"), named("coral")) > harmony(named("red"), named("green"))
