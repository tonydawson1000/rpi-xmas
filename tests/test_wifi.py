"""Wi-Fi: parsing nmcli's output and calling the root helper, with a fake `run` (no real nmcli)."""

import subprocess

import pytest

from rpi_xmas.tinsel.wifi import (
    HELPER,
    Network,
    Wifi,
    WifiError,
    parse_scan,
    split_terse,
    validate_credentials,
)

SCAN = "\n".join(
    [
        "*:HomeWifi:72:WPA2",
        " :Galaxy S24 1234:90:WPA2 WPA3",
        " :HomeWifi:40:WPA2",  # the same network on another access point: keep the strongest
        " ::55:WPA2",  # a hidden network: no name, so leave it out
        r" :Cafe\: Free:30:",  # nmcli escapes ':' in names as '\:'; no security = open
    ]
)


class FakeRun:
    """Stands in for subprocess.run: records each call and returns canned output."""

    def __init__(self, stdout="", returncode=0, stderr=""):
        self.calls = []
        self.result = (stdout, returncode, stderr)

    def __call__(self, args, **kwargs):
        self.calls.append((args, kwargs))
        stdout, returncode, stderr = self.result
        return subprocess.CompletedProcess(args, returncode, stdout, stderr)


def test_split_terse_honours_escaped_colons():
    assert split_terse(r" :Cafe\: Free:30:") == [" ", "Cafe: Free", "30", ""]
    assert split_terse(r"*:back\\slash:1:WPA2") == ["*", "back\\slash", "1", "WPA2"]


def test_parse_scan_dedupes_sorts_and_drops_hidden():
    assert parse_scan(SCAN) == [
        Network("HomeWifi", 72, secure=True, in_use=True),
        Network("Galaxy S24 1234", 90, secure=True, in_use=False),
        Network("Cafe: Free", 30, secure=False, in_use=False),
    ]


@pytest.mark.parametrize(
    ("ssid", "password"),
    [
        ("", "password123"),  # no name
        ("x" * 33, "password123"),  # names are at most 32 bytes
        ("bad\nname", "password123"),  # no control characters
        ("Home", "short"),  # WPA passwords are 8-63 characters...
        ("Home", "x" * 64),
        ("Home", "pässword123"),  # ...of plain printable ASCII
        ("Home", "pass\nword123"),
        (None, "password123"),
    ],
)
def test_validate_credentials_rejects_bad_input(ssid, password):
    with pytest.raises(ValueError):
        validate_credentials(ssid, password)


@pytest.mark.parametrize("password", ["", "correct horse battery"])
def test_validate_credentials_accepts_open_and_wpa_networks(password):
    validate_credentials("Friend's Wi-Fi 🎄", password)


def test_scan_runs_the_helper_through_sudo():
    run = FakeRun(SCAN)
    networks = Wifi(run=run).scan()
    assert networks[0].ssid == "HomeWifi"
    assert run.calls[0][0] == ["sudo", "-n", HELPER, "scan"]


def test_status_reads_the_network_in_use_without_sudo():
    run = FakeRun(SCAN)
    status = Wifi(run=run, get_ip=lambda: "192.168.1.161", hostname="tinsel").status()
    assert status.to_dict() == {"ssid": "HomeWifi", "ip": "192.168.1.161", "hostname": "tinsel"}
    assert run.calls[0][0][0] == "nmcli"


def test_join_saves_the_network_then_switches_in_the_background():
    run, spawned = FakeRun(), []
    Wifi(run=run, spawn=lambda args, **kw: spawned.append((args, kw))).join("Friend", "password123")
    args, kwargs = run.calls[0]
    assert args == ["sudo", "-n", HELPER, "add", "0"]
    assert kwargs["input"] == "Friend\npassword123\n"  # the password never goes on a command line
    assert spawned[0][0] == ["sudo", "-n", HELPER, "switch", "Friend"]
    assert spawned[0][1]["start_new_session"] is True  # carries on after the web request ends


def test_join_validates_before_running_anything():
    run, spawned = FakeRun(), []
    with pytest.raises(ValueError):
        Wifi(run=run, spawn=lambda *a, **k: spawned.append(a)).join("Friend", "short")
    assert run.calls == [] and spawned == []


def test_a_failing_helper_raises_wifi_error_with_its_message():
    with pytest.raises(WifiError, match="sudo: a password is required"):
        Wifi(run=FakeRun(returncode=1, stderr="sudo: a password is required\n")).scan()


def test_missing_tools_raise_wifi_error():
    def run(args, **kwargs):
        raise FileNotFoundError(args[0])

    with pytest.raises(WifiError, match="make wifi-setup"):
        Wifi(run=run).scan()
