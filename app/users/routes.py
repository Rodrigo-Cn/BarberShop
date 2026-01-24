from flask import Blueprint, session, redirect, url_for, abort

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/users"
)

# 🔹 CLIENTE
@users_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "client":
        abort(403)

    return "Dashboard do Cliente"


# 🔹 BARBEIRO
@users_bp.route("/barber")
def barber_dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "barber":
        abort(403)

    return "Dashboard do Barbeiro"


# 🔹 ADMIN
@users_bp.route("/admin")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "admin":
        abort(403)

    return "Dashboard do Administrador"
