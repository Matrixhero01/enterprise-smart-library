import os

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect

from database.auth_db import init_auth_db

csrf = CSRFProtect()


def create_app():
    """Create and configure the Flask application."""

    app = Flask(__name__)

    secret_key = os.environ.get("SECRET_KEY")

    if not secret_key:
        secret_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "instance",
            "secret_key"
        )

        with open(secret_path, "r", encoding="utf-8") as secret_file:
            secret_key = secret_file.read().strip()

    app.secret_key = secret_key

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    csrf.init_app(app)
    init_auth_db()

    from app.routes.api import api_bp
    from app.routes.auth import auth_bp, login_required

    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(auth_bp)

    @app.route("/")
    @login_required
    def index():
        """Display the Smart Library dashboard."""
        return render_template("index.html")

    return app
