from io import BytesIO

import pytest
from PIL import Image

from app.ai.tagger import TaggerUnavailable, Tags
from app.api.routes import wardrobe


@pytest.fixture
def tagger(monkeypatch):
    class FakeTagger:
        def tag(self, image):
            return Tags("sweater", 0.91, ["casual", "preppy"])

    monkeypatch.setattr(wardrobe, "fashion_tagger", FakeTagger())


def photo(format="JPEG", color="#CC2B30", **save_options) -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (80, 80), color).save(buffer, format, **save_options)
    return buffer.getvalue()


def upload(client, data, name="photo.jpg", type="image/jpeg"):
    return client.post("/wardrobe/upload", files={"file": (name, data, type)})


def test_upload_then_list(client, tagger):
    response = upload(client, photo())
    assert response.status_code == 201
    body = response.json()
    assert body["confidence"] == 0.91
    assert body["item"]["category"] == "sweater"
    assert body["item"]["season"] == ["fall", "winter"]
    assert body["item"]["colors"][0]["name"] == "red"

    assert [i["id"] for i in client.get("/wardrobe").json()] == [body["item"]["id"]]
    assert client.get(body["item"]["image_url"]).headers["content-type"] == "image/jpeg"


def test_upload_drops_photo_metadata(client, tagger):
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"
    url = upload(client, photo(exif=exif)).json()["item"]["image_url"]
    assert b"SecretCamera" not in client.get(url).content


@pytest.mark.parametrize("data", [b"<html>not a photo</html>", b"", photo("GIF"), photo()[:300]])
def test_upload_rejects_unreadable_files(client, tagger, data):
    assert upload(client, data).status_code == 415
    assert client.get("/wardrobe").json() == []


def test_upload_rejects_large_files(client, tagger):
    assert upload(client, b"0" * (10 * 1024 * 1024 + 1)).status_code == 413


def test_upload_without_model(client, monkeypatch):
    def unavailable(image):
        raise TaggerUnavailable("offline")

    monkeypatch.setattr(wardrobe.fashion_tagger, "tag", unavailable)
    assert upload(client, photo()).status_code == 503


def test_correcting_an_item(client, add):
    item = add("t-shirt", "white")
    response = client.patch(
        f"/wardrobe/{item.id}", json={"category": "coat", "color": "navy", "brand": "Mango"}
    )
    body = response.json()
    assert (body["category"], body["brand"]) == ("coat", "Mango")
    assert [c["name"] for c in body["colors"]] == ["navy"]
    assert body["season"] == ["fall", "winter"]
    assert body["style_tags"] == ["casual"]  # untouched


@pytest.mark.parametrize("change", [{"category": "spaceship"}, {"color": "x"}, {"user_id": "me"}])
def test_invalid_corrections(client, add, change):
    assert client.patch(f"/wardrobe/{add('t-shirt').id}", json=change).status_code == 422


def test_delete(client, add):
    item = add("t-shirt")
    assert client.delete(f"/wardrobe/{item.id}").status_code == 204
    assert client.get("/wardrobe").json() == []
    assert client.get(f"/wardrobe/{item.id}").status_code == 404
    assert client.delete(f"/wardrobe/{item.id}").status_code == 404


def test_options(client):
    options = client.get("/wardrobe/options").json()
    assert "jeans" in options["categories"]
    assert {"name": "navy", "hex": "#1F2A4D"} in options["colors"]
