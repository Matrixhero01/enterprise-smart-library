
from flask import Flask


def create_app():
    """Create and configure the Flask application."""

    app = Flask(__name__)

    from app.routes.api import api_bp

    app.register_blueprint(api_bp, url_prefix="/api")

    return app
