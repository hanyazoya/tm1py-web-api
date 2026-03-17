from flask import Flask
import json, os

def create_app():
    app = Flask(__name__)

    config_path = os.path.join(os.path.dirname(__file__), "..", "config.json")
    with open(config_path) as f:
        config = json.load(f)

    app.config["AUTH_USERNAME"] = config["api_auth"]["auth_username"]
    app.config["AUTH_PASSWORD"] = config["api_auth"]["auth_password"]

    # Register routes
    from .routes import register_routes
    register_routes(app)

    return app