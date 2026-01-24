from flask import Blueprint
from app.auth import views

auth_bp = Blueprint("auth", __name__)

auth_bp.add_url_rule(
    "/",
    view_func=views.login,
    methods=["GET", "POST"]
)

auth_bp.add_url_rule(
    "/login",
    view_func=views.login,
    methods=["GET", "POST"]
)

auth_bp.add_url_rule(
    "/register",
    view_func=views.register,
    methods=["GET", "POST"]
)

auth_bp.add_url_rule(
    "/register/barber",
    view_func=views.register_barber,
    methods=["GET", "POST"]
)

auth_bp.add_url_rule(
    "/logout",
    view_func=views.logout
)
