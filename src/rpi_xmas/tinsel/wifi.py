"""Wi-Fi for a portable tinsel: see where it is, scan for networks and join a new one.

NetworkManager runs the Wi-Fi on Pi OS, and `nmcli` is its command line. Reading the current
network needs no special rights, but scanning and saving a network do, so those go through
`scripts/tinsel-wifi`, a small root-owned helper that `make wifi-setup` installs with a sudoers
rule allowing only that one program. Think of it as a narrow service account: the web app can ask
it for four things and nothing else.

Fail-safe: every saved network has an autoconnect priority. Home and networks added here are 0,
the phone hotspot is -10. If a new network won't connect (a typo in the password, say), the helper
forgets it and NetworkManager drops back to the best network in range, usually the hotspot.
"""

import socket
import subprocess
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace

HELPER = "/usr/local/sbin/tinsel-wifi"
PRIORITY = 0  # networks added from the phone; the hotspot is -10, so these win when in range


class WifiError(RuntimeError):
    """nmcli or the helper failed: the message says why, for the phone page."""


@dataclass(frozen=True)
class Network:
    ssid: str
    signal: int  # 0-100
    secure: bool
    in_use: bool

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Status:
    ssid: str | None
    ip: str | None
    hostname: str

    def to_dict(self) -> dict:
        return asdict(self)


def split_terse(line: str) -> list[str]:
    """Split one line of `nmcli -t` output. Fields are ':'-separated; a ':' or '\\' inside a field
    comes escaped with a backslash (so "Cafe\\: Free" is the name "Cafe: Free")."""
    fields, field, escaped = [], [], False
    for char in line:
        if escaped:
            field.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == ":":
            fields.append("".join(field))
            field = []
        else:
            field.append(char)
    fields.append("".join(field))
    return fields


def parse_scan(text: str) -> list[Network]:
    """Networks from `nmcli -t -f IN-USE,SSID,SIGNAL,SECURITY device wifi list`: one per name
    (the strongest access point), hidden ones left out, the one in use first, then strongest."""
    best: dict[str, Network] = {}
    for line in text.splitlines():
        fields = split_terse(line)
        if len(fields) != 4 or not fields[1]:
            continue
        in_use, ssid, signal, security = fields
        network = Network(
            ssid,
            int(signal) if signal.isdigit() else 0,
            secure=security.strip() not in ("", "--"),
            in_use=in_use.strip() == "*",
        )
        seen = best.get(ssid)
        if seen is None or network.signal > seen.signal:
            best[ssid] = network
        if seen is not None and (seen.in_use or network.in_use):
            best[ssid] = replace(best[ssid], in_use=True)
    return sorted(best.values(), key=lambda n: (not n.in_use, -n.signal, n.ssid.lower()))


def validate_credentials(ssid: object, password: object) -> None:
    """Raise ValueError unless this is a Wi-Fi name and password NetworkManager can use.
    The helper checks the same rules again, since it's the part that runs as root."""
    if not isinstance(ssid, str) or not 1 <= len(ssid.encode()) <= 32:
        raise ValueError("the network name must be 1 to 32 characters")
    if any(ord(char) < 32 or ord(char) == 127 for char in ssid):
        raise ValueError("the network name can't contain control characters")
    if not isinstance(password, str):
        raise ValueError("send a password (empty for an open network)")
    if password and not (8 <= len(password) <= 63 and all(32 <= ord(c) < 127 for c in password)):
        raise ValueError("Wi-Fi passwords are 8 to 63 plain characters (or empty for open Wi-Fi)")


def current_ip() -> str | None:
    """This Pi's IPv4 address on its current network, or None if it has none.

    Connecting a UDP socket sends nothing: it only asks the kernel which address it would use."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))  # TEST-NET-1: never a real host
            return probe.getsockname()[0]
        except OSError:
            return None


class Wifi:
    """The real thing, over nmcli. `run`, `spawn` and `get_ip` are swappable for tests."""

    def __init__(
        self,
        run: Callable[..., subprocess.CompletedProcess] = subprocess.run,
        spawn: Callable[..., object] = subprocess.Popen,
        get_ip: Callable[[], str | None] = current_ip,
        hostname: str | None = None,
        helper: str = HELPER,
    ):
        self._run, self._spawn, self._get_ip = run, spawn, get_ip
        self.hostname = hostname or socket.gethostname()
        self.helper = helper

    def status(self) -> Status:
        """Which network tinsel is on now, and its address there."""
        try:
            fields = "IN-USE,SSID,SIGNAL,SECURITY"
            text = self._call(
                ["nmcli", "-t", "-f", fields, "device", "wifi", "list", "--rescan", "no"]
            )
            ssid = next((n.ssid for n in parse_scan(text) if n.in_use), None)
        except WifiError:
            ssid = None  # still show the IP and name if nmcli isn't there
        return Status(ssid, self._get_ip(), self.hostname)

    def scan(self) -> list[Network]:
        """Look for networks in range (takes a few seconds)."""
        return parse_scan(self._call(self._sudo("scan"), timeout=30))

    def join(self, ssid: str, password: str) -> None:
        """Save the network, then switch to it in the background.

        Switching drops the phone's connection, so it happens in its own process a couple of
        seconds later, after this web request has answered."""
        validate_credentials(ssid, password)
        self._call(self._sudo("add", str(PRIORITY)), input=f"{ssid}\n{password}\n")
        try:
            self._spawn(self._sudo("switch", ssid), start_new_session=True)
        except OSError as error:
            raise WifiError(f"couldn't start the switch: {error}") from error

    def _sudo(self, *args: str) -> list[str]:
        return ["sudo", "-n", self.helper, *args]  # -n: fail rather than wait for a password

    def _call(self, args: list[str], **kwargs) -> str:
        try:
            result = self._run(args, capture_output=True, text=True, check=False, **kwargs)
        except FileNotFoundError as error:
            raise WifiError(
                f"{error.filename or args[0]} not found: run make wifi-setup"
            ) from error
        except subprocess.TimeoutExpired as error:
            raise WifiError("Wi-Fi took too long to answer, try again") from error
        if result.returncode != 0:
            raise WifiError((result.stderr or result.stdout or "Wi-Fi command failed").strip())
        return result.stdout
