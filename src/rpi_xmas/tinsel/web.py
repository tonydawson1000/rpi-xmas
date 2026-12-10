"""The phone remote: a small Flask app over a TreeController.

Like an ASP.NET Web API controller, each route is one small function. The routes only translate
HTTP to and from TreeController calls; all the rules live in the controller.

    GET   /             the remote page
    GET   /api/state    {"pattern": "twinkle", "brightness": 0.1, "interval": 0.1, "on": true}
    PATCH /api/state    send any of those fields to change them; 400 with {"error": ...} if invalid
    GET   /api/patterns ["twinkle", "rainbow", "aurora", "twinkle-red", ..., "blue"]
"""

from flask import Flask, jsonify, render_template, request

from rpi_xmas.patterns import FLASHING, GROUPS, PATTERNS
from rpi_xmas.tinsel.controller import MAX_INTERVAL, MIN_INTERVAL, TreeController


def create_app(controller: TreeController) -> Flask:
    """Build the app around a controller (dependency injection, so tests pass in their own)."""
    app = Flask(__name__)

    @app.get("/")
    def home():
        return render_template(
            "index.html",
            groups=GROUPS,
            flashing=FLASHING,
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

    return app
