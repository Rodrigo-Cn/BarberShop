from flask import Blueprint, session, redirect, url_for, abort
from app.users import views

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/users"
)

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
    "/barber/clients",
    view_func=views.barber_clients
)

users_bp.add_url_rule(
    "/<int:user_id>/delete",
    view_func=views.delete_user,
    methods=["POST"]
)

users_bp.add_url_rule(
    "client/<int:user_id>/delete",
    view_func=views.delete_client,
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

users_bp.add_url_rule(
    "/client/barbers",
    view_func=views.client_barbers
)

users_bp.add_url_rule(
    "/upload/image",
    view_func=views.upload_profile_photo,
    methods=["POST"]
)