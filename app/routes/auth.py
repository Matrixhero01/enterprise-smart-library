from functools import wraps

from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    """Require an authenticated account for website pages."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "account_id" not in session:
            flash("Please sign in to continue.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Require an administrator for website pages."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "account_id" not in session:
            flash("Please sign in first.", "error")
            return redirect(url_for("auth.login"))

        if session.get("account_role") != "Admin":
            flash("Administrator access required.", "error")
            return redirect(url_for("index"))

        return view(*args, **kwargs)

    return wrapped_view


def api_login_required(view):
    """Require authentication for API endpoints."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "account_id" not in session:
            return jsonify({"error": "Authentication required."}), 401

        return view(*args, **kwargs)

    return wrapped_view


def api_admin_required(view):
    """Require administrator access for API endpoints."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "account_id" not in session:
            return jsonify({"error": "Authentication required."}), 401

        if session.get("account_role") != "Admin":
            return jsonify({"error": "Administrator access required."}), 403

        return view(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if "account_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            AuthService.register(
                name=request.form.get("name"),
                email=request.form.get("email"),
                password=request.form.get("password"),
                role="Member"
            )

            flash("Account created successfully. Please sign in.", "success")
            return redirect(url_for("auth.login"))

        except ValueError as error:
            flash(str(error), "error")

    return render_template("signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "account_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        account = AuthService.authenticate(
            request.form.get("email"),
            request.form.get("password")
        )

        if account:
            session.clear()
            session["account_id"] = account["id"]
            session["account_name"] = account["name"]
            session["account_email"] = account["email"]
            session["account_role"] = account["role"]

            flash("Welcome back!", "success")
            return redirect(url_for("index"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
