"""The phone remote: a small Flask app over a TreeController.

Like an ASP.NET Web API controller, each route is one small function. The routes only translate
HTTP to and from TreeController calls; all the rules live in the controller.

    GET   /             the remote page
    GET   /api/state    {"pattern": "twinkle", "brightness": 0.1, "interval": 0.1, "on": true}
    PATCH /api/state    send any of those fields to change them; 400 with {"error": ...} if invalid
    GET   /api/patterns ["twinkle", "rainbow", "aurora", "twinkle-red", ..., "blue"]

    GET   /wifi                the Wi-Fi page
    GET   /api/wifi            {"ssid": "HomeWifi", "ip": "192.168.1.161", "hostname": "tinsel"}
    GET   /api/wifi/networks   networks in range: [{"ssid", "signal", "secure", "in_use"}, ...]
    POST  /api/wifi            {"ssid": ..., "password": ...}: save it and switch to it (202)
    POST  /api/wifi/flash-ip   flash the IP's last number on the tree (202)
"""

from flask import Flask, jsonify, render_template, request

from rpi_xmas.patterns import FLASHING, GROUPS, PATTERNS, STYLES
from rpi_xmas.tinsel.announce import ip_steps
from rpi_xmas.tinsel.controller import MAX_INTERVAL, MIN_INTERVAL, TreeController
from rpi_xmas.tinsel.wifi import Wifi, WifiError


def create_app(controller: TreeController, wifi: Wifi | None = None) -> Flask:
    """Build the app around a controller and Wi-Fi (injected, so tests can pass in fakes)."""
    app = Flask(__name__)
    wifi = wifi or Wifi()

    @app.get("/")
    def home():
        return render_template(
            "index.html",
            groups=GROUPS,
            flashing=FLASHING,
            styles=STYLES,
            min_interval=MIN_INTERVAL,
            max_interval=MAX_INTERVAL,
        )

    @app.get("/api/state")
    def get_state():
        return jsonify(controller.state().to_dict())

    @app.patch("/api/state")
    def patch_state():
        changes = request.get_json(silent=True)
        if not isinstance(changes, dict):
            return jsonify(error='send a JSON object, e.g. {"pattern": "rainbow"}'), 400
        try:
            return jsonify(controller.update(changes).to_dict())
        except ValueError as error:
            return jsonify(error=str(error)), 400

    @app.get("/api/patterns")
    def get_patterns():
        return jsonify(list(PATTERNS))

    @app.get("/wifi")
    def wifi_page():
        return render_template("wifi.html")

    @app.get("/api/wifi")
    def get_wifi():
        return jsonify(wifi.status().to_dict())

    @app.get("/api/wifi/networks")
    def scan_networks():
        return jsonify([network.to_dict() for network in wifi.scan()])

    @app.post("/api/wifi")
    def join_network():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(error='send a JSON object, e.g. {"ssid": "...", "password": "..."}'), 400
        ssid, password = body.get("ssid"), body.get("password")
        try:
            wifi.join(ssid, password)
        except ValueError as error:
            return jsonify(error=str(error)), 400
        port = request.host.rpartition(":")[2] or "80"
        message = (
            f"Switching to {ssid}. Join your phone to {ssid} too, then open "
            f"http://{wifi.status().hostname}.local:{port} "
            "or watch the tree flash its new address. "
            "If it can't connect, tinsel forgets it and goes back to your hotspot within a minute."
        )
        return jsonify(message=message), 202

    @app.post("/api/wifi/flash-ip")
    def flash_ip():
        ip = wifi.status().ip
        if not ip:
            return jsonify(error="tinsel has no IP address right now"), 503
        controller.announce(ip_steps(ip, controller.layout.pixels))
        return jsonify(ip=ip), 202

    @app.errorhandler(WifiError)
    def wifi_failed(error: WifiError):
        return jsonify(error=str(error)), 503

    return app
