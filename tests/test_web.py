"""The Flask app: a thin HTTP layer over TreeController, tested with Flask's test client."""

import pytest

from rpi_xmas.common.config import Settings
from rpi_xmas.patterns import Layout
from rpi_xmas.tinsel.controller import TreeController
from rpi_xmas.tinsel.web import create_app
from rpi_xmas.tinsel.wifi import Network, Status, WifiError, validate_credentials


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
        "twinkle-rainbow", "twinkle-aurora",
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


def test_home_page_has_a_solid_twinkle_switch(client):
    html = client.get("/").get_data(as_text=True)
    assert 'data-style="solid"' in html and 'data-style="twinkle"' in html
    assert '"twinkle-rainbow"' in html and '"twinkle-aurora"' in html  # what the switch sends


def test_disco_button_carries_a_flashing_lights_warning(client):
    html = client.get("/").get_data(as_text=True)
    assert 'data-pattern="disco" data-flashing="true"' in html
    assert "flashing" in html.lower() and "photosensitive" in html.lower()
    assert 'data-pattern="twinkle" data-flashing' not in html


class FakeWifi:
    """Stands in for rpi_xmas.tinsel.wifi.Wifi: no nmcli, no sudo."""

    def __init__(self, error=None):
        self.joined, self.error = [], error

    def status(self):
        return Status(ssid="Galaxy S24 1234", ip="192.168.43.7", hostname="tinsel")

    def scan(self):
        if self.error:
            raise self.error
        return [Network("Friend", 80, secure=True, in_use=False)]

    def join(self, ssid, password):
        validate_credentials(ssid, password)
        self.joined.append((ssid, password))


@pytest.fixture
def wifi():
    return FakeWifi()


@pytest.fixture
def wifi_client(wifi):
    controller = TreeController(Layout.from_levels([1, 2, 9]), Settings(brightness=0.1))
    app = create_app(controller, wifi=wifi)
    app.config["controller"] = controller
    return app.test_client()


def test_home_page_links_to_the_wifi_page(client):
    assert 'href="/wifi"' in client.get("/").get_data(as_text=True)


def test_wifi_page(wifi_client):
    page = wifi_client.get("/wifi")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "Wi-Fi" in html and "tinsel.local" in html


def test_get_wifi_status(wifi_client):
    assert wifi_client.get("/api/wifi").json == {
        "ssid": "Galaxy S24 1234", "ip": "192.168.43.7", "hostname": "tinsel",
    }  # fmt: skip


def test_scan_networks(wifi_client):
    assert wifi_client.get("/api/wifi/networks").json == [
        {"ssid": "Friend", "signal": 80, "secure": True, "in_use": False}
    ]


def test_scan_failure_is_a_503_with_the_reason():
    controller = TreeController(Layout.from_levels([1, 2, 9]), Settings())
    client = create_app(controller, wifi=FakeWifi(WifiError("run make wifi-setup"))).test_client()
    response = client.get("/api/wifi/networks")
    assert response.status_code == 503
    assert "make wifi-setup" in response.json["error"]


def test_join_accepts_and_switches(wifi_client, wifi):
    response = wifi_client.post("/api/wifi", json={"ssid": "Friend", "password": "password123"})
    assert response.status_code == 202
    assert "Friend" in response.json["message"]
    assert wifi.joined == [("Friend", "password123")]


@pytest.mark.parametrize(
    "body",
    [{"ssid": "Friend", "password": "short"}, {"ssid": "Friend"}, ["Friend"], None],
)
def test_join_rejects_bad_requests_with_400(wifi_client, wifi, body):
    response = wifi_client.post("/api/wifi", json=body)
    assert response.status_code == 400
    assert "error" in response.json
    assert wifi.joined == []


def test_flash_ip_queues_the_ip_on_the_tree(wifi_client):
    response = wifi_client.post("/api/wifi/flash-ip")
    assert response.status_code == 202
    controller = wifi_client.application.config["controller"]
    assert controller.next_frame().interval == 1.0  # the white "here it comes" flash
