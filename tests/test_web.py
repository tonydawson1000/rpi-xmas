"""The Flask app: a thin HTTP layer over TreeController, tested with Flask's test client."""

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import Layout
from rpi_xmas.tinsel.controller import TreeController
from rpi_xmas.tinsel.web import create_app


@pytest.fixture
def client():
    controller = TreeController(Layout.from_levels([1, 2, 9]), Settings(brightness=0.1))
    return create_app(controller).test_client()


def test_home_page_lists_the_patterns(client):
    page = client.get("/")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    for text in ("Patterns", "Twinkle in one colour", "Solid colour", "Disco (flashing lights)"):
        assert text in html
    for name in ("twinkle", "rainbow", "aurora", "twinkle-red", "red", "green", "blue"):
        assert f'data-pattern="{name}"' in html


def test_get_state(client):
    response = client.get("/api/state")
    assert response.status_code == 200
    assert response.json == {"pattern": "twinkle", "brightness": 0.1, "interval": 0.1, "on": True}


def test_get_patterns(client):
    assert client.get("/api/patterns").json == [
        "twinkle", "rainbow", "aurora",
        "twinkle-red", "twinkle-green", "twinkle-blue",
        "red", "green", "blue",
        "disco",
    ]  # fmt: skip


def test_patch_state_changes_the_tree(client):
    response = client.patch("/api/state", json={"pattern": "rainbow", "brightness": 0.2})
    assert response.status_code == 200
    assert response.json["pattern"] == "rainbow"
    assert client.get("/api/state").json["brightness"] == 0.2


@pytest.mark.parametrize("body", [{"pattern": "techno"}, ["not", "an", "object"], None])
def test_patch_rejects_bad_requests_with_400(client, body):
    response = client.patch("/api/state", json=body)
    assert response.status_code == 400
    assert "error" in response.json
    assert client.get("/api/state").json["pattern"] == "twinkle"  # unchanged


def test_patch_to_a_solid_colour(client):
    response = client.patch("/api/state", json={"pattern": "green"})
    assert response.status_code == 200
    assert response.json["pattern"] == "green"


def test_disco_button_carries_a_flashing_lights_warning(client):
    html = client.get("/").get_data(as_text=True)
    assert 'data-pattern="disco" data-flashing="true"' in html
    assert "flashing" in html.lower() and "photosensitive" in html.lower()
    assert 'data-pattern="twinkle" data-flashing' not in html
