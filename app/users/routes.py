from flask import Blueprint, session, redirect, url_for, abort
from app.users import views

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/users"
)

@users_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "client":
        abort(403)

    return "Dashboard do Cliente"

@users_bp.route("/barber")
def barber_dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("user_type") != "barber":
        abort(403)

    return "Dashboard do Barbeiro"

users_bp.add_url_rule(
    "/admin",
    view_func=views.admin_dashboard
)

users_bp.add_url_rule(
    "/admin/barbers",
    view_func=views.admin_barbers
)

users_bp.add_url_rule(
    "/admin/services",
    view_func=views.admin_services
)

users_bp.add_url_rule(
    "/admin/clients",
    view_func=views.admin_clients
)

users_bp.add_url_rule(
    "/<int:user_id>/delete",
    view_func=views.delete_user,
    methods=["POST"]
)

users_bp.add_url_rule(
    "barber/<int:barber_id>/update",
    view_func=views.edit_barber,
    methods=["POST"]
)

users_bp.add_url_rule(
    "/profile/update",
    view_func=views.edit_profile,
    methods=["POST"]
)
