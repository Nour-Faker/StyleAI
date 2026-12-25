"""Color naming, extraction from photos, and color harmony."""

import colorsys
import math
from collections import Counter

from PIL import Image, ImageDraw

# Reference color for each name we use
PALETTE = {
    "white": "#F8F8F8", "ivory": "#F5F0DC", "cream": "#EFE3C2", "beige": "#D9C7A7",
    "silver": "#B4B6B8", "gray": "#8A8C8E", "charcoal": "#46484B", "black": "#1A1A1C",
    "navy": "#1F2A4D", "blue": "#2F62B5", "sky blue": "#8FC1E8", "teal": "#1F7F7C",
    "green": "#2F8A46", "olive": "#6E6B35", "sage": "#A3B395", "lime": "#D3E36B",
    "light yellow": "#EBE79C", "yellow": "#F2D336", "mustard": "#C9972B",
    "orange": "#EB7F2D", "rust": "#A8492A",
    "coral": "#F27F69", "red": "#CC2B30", "burgundy": "#6B1F33", "pink": "#F0B3C4",
    "hot pink": "#E43F8F", "purple": "#74409A", "lavender": "#BBA9DE",
    "tan": "#C29F78", "camel": "#B5874F", "brown": "#6A4630",
}  # fmt: skip

# Colors that go with anything
NEUTRALS = {
    "white", "ivory", "cream", "beige", "silver", "gray", "charcoal", "black",
    "navy", "tan", "camel", "brown",
}  # fmt: skip

# The only names allowed for colors with almost no tint
_ACHROMATIC = {"white", "silver", "gray", "charcoal", "black"}
_ACHROMATIC_CHROMA = 9

_MARKER = (255, 0, 255)  # painted over the background


def _hex_to_rgb(value: str) -> tuple[int, int, int]:
    return tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))


def _to_lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    """sRGB to CIELAB, where distance roughly matches how different two colors look."""
    r, g, b = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb)
    )
    xyz = (
        (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047,
        0.2126 * r + 0.7152 * g + 0.0722 * b,
        (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883,
    )
    x, y, z = (t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in xyz)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


_PALETTE_LAB = {name: _to_lab(_hex_to_rgb(value)) for name, value in PALETTE.items()}


def color_name(rgb: tuple[int, int, int]) -> str:
    lab = _to_lab(rgb)
    achromatic = math.hypot(lab[1], lab[2]) < _ACHROMATIC_CHROMA
    names = _ACHROMATIC if achromatic else _PALETTE_LAB.keys() - _ACHROMATIC
    if achromatic:  # only lightness matters here
        return min(names, key=lambda n: abs(lab[0] - _PALETTE_LAB[n][0]))
    return min(names, key=lambda n: math.dist(lab, _PALETTE_LAB[n]))


def _garment_pixels(image: Image.Image) -> list[tuple[int, int, int]]:
    """Pixels left after flood-filling the backdrop from the edges of the photo."""
    image = image.convert("RGB")
    image.thumbnail((240, 240))
    width, height = image.size
    everything = list(image.get_flattened_data())

    filled = image.copy()
    seeds = [
        (x, y)
        for x in (0, width // 2, width - 1)
        for y in (0, height // 2, height - 1)
        if (x, y) != (width // 2, height // 2)
    ]
    for seed in seeds:
        if filled.getpixel(seed) != _MARKER:
            ImageDraw.floodfill(filled, seed, _MARKER, thresh=30)
    garment = [p for p in filled.get_flattened_data() if p != _MARKER]

    # The fill swallowed the garment (e.g. white on white): use the whole photo
    return garment if len(garment) >= 0.05 * len(everything) else everything


def extract_colors(image: Image.Image, limit: int = 4) -> list[dict]:
    """Main colors of the garment as [{hex, name, pct}], largest share first."""
    pixels = _garment_pixels(image)
    strip = Image.new("RGB", (len(pixels), 1))
    strip.putdata(pixels)
    quantized = strip.quantize(colors=12, method=Image.Quantize.MEDIANCUT).convert("RGB")

    shares: Counter[str] = Counter()
    biggest: dict[str, tuple[int, tuple[int, int, int]]] = {}
    for count, rgb in quantized.getcolors():
        name = color_name(rgb)
        shares[name] += count
        biggest[name] = max(biggest.get(name, (0, rgb)), (count, rgb))

    return [
        {
            "hex": "#{:02X}{:02X}{:02X}".format(*biggest[name][1]),
            "name": name,
            "pct": round(100 * count / len(pixels), 1),
        }
        for name, count in shares.most_common(limit)
        if count >= 0.03 * len(pixels)
    ]


def harmony(a: dict | None, b: dict | None) -> float:
    """How well two main colors go together, from 0 (clash) to 1."""
    if not a or not b or a["name"] in NEUTRALS or b["name"] in NEUTRALS:
        return 1.0
    hue_a, hue_b = (
        colorsys.rgb_to_hsv(*(v / 255 for v in _hex_to_rgb(c["hex"])))[0] * 360 for c in (a, b)
    )
    gap = abs(hue_a - hue_b)
    gap = min(gap, 360 - gap)
    if gap <= 30:  # neighbours on the color wheel
        return 1.0
    if gap >= 150:  # opposites
        return 0.85
    return 0.6 if gap <= 60 else 0.3
