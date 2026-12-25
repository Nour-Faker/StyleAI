import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.ai.stylist import StylistUnavailable
from app.services import recommendations


@pytest.fixture
def basics(add):
    return [add("t-shirt"), add("jeans", "navy"), add("sneakers")]


def today(client, occasion="casual"):
    return client.get("/recommendations/today", params={"occasion": occasion})


def feedback(client, outfit_id, value):
    return client.post(f"/recommendations/{outfit_id}/feedback", json={"feedback": value})


def test_todays_outfit(client, basics, monkeypatch):
    monkeypatch.setattr(recommendations, "explain_outfit", lambda *_: "Parce que.")
    body = today(client).json()
    assert {i["category"] for i in body["items"]} == {"t-shirt", "jeans", "sneakers"}
    assert body["explanation"] == "Parce que."
    assert body["weather"]["temperature_c"] == 18
    assert today(client).json()["id"] == body["id"]  # same outfit all day


def test_explanation_is_added_once_the_stylist_is_back(client, basics, monkeypatch):
    def unavailable(*_):
        raise StylistUnavailable("not running")

    monkeypatch.setattr(recommendations, "explain_outfit", unavailable)
    first = today(client)
    assert first.status_code == 200
    assert first.json()["explanation"] is None

    monkeypatch.setattr(recommendations, "explain_outfit", lambda *_: "Me revoilà.")
    second = today(client).json()
    assert (second["id"], second["explanation"]) == (first.json()["id"], "Me revoilà.")


def test_missing_pieces_are_named(client, add):
    add("t-shirt")
    response = today(client)
    assert response.status_code == 409
    assert "un bas et des chaussures" in response.json()["detail"]


def test_skip_suggests_another_until_none_are_left(client, basics, add):
    add("sweater")
    first = today(client).json()
    feedback(client, first["id"], "skip")
    second = today(client).json()
    assert {i["id"] for i in first["items"]} != {i["id"] for i in second["items"]}
    feedback(client, second["id"], "skip")
    assert today(client).status_code == 409
    assert today(client, "work").status_code == 200  # other occasions are not affected


def test_wearing_counts_once_and_sticks(client, basics):
    outfit = today(client).json()
    feedback(client, outfit["id"], "worn_today")
    feedback(client, outfit["id"], "worn_today")
    assert feedback(client, outfit["id"], "like").json()["feedback"] == "worn_today"
    for item in client.get("/wardrobe").json():
        assert item["times_worn"] == 1
        assert item["last_worn_at"].endswith("Z")


def test_deleting_an_item_replaces_the_outfit(client, basics, add):
    outfit = today(client).json()
    add("jeans", "black")
    client.delete(f"/wardrobe/{basics[1].id}")
    replacement = today(client).json()
    assert replacement["id"] != outfit["id"]
    assert basics[1].id not in {i["id"] for i in replacement["items"]}


def test_history_has_liked_and_worn_outfits(client, basics):
    outfit = today(client).json()
    assert client.get("/recommendations/history").json() == []
    feedback(client, outfit["id"], "like")
    client.delete(f"/wardrobe/{basics[0].id}")
    (entry,) = client.get("/recommendations/history").json()
    assert len(entry["items"]) == 3  # deleted clothes still show in past outfits


def test_bad_requests(client, basics):
    assert today(client, "moonwalk").status_code == 422
    assert feedback(client, "nope", "like").status_code == 404
    assert feedback(client, today(client).json()["id"], "meh").status_code == 422


def test_simultaneous_requests_share_one_outfit(client, basics, monkeypatch):
    calls = []

    def slow_explanation(*_):
        calls.append(1)
        time.sleep(0.2)
        return "ok"

    monkeypatch.setattr(recommendations, "explain_outfit", slow_explanation)
    with ThreadPoolExecutor(2) as pool:
        ids = {r.json()["id"] for r in pool.map(today, [client, client])}
    assert len(ids) == len(calls) == 1
