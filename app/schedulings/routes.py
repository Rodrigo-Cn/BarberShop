from flask import Blueprint
from app.schedulings import views

schedulings_bp = Blueprint(
    'schedulings',
    __name__,
    url_prefix='/schedulings'
)

schedulings_bp.add_url_rule(
    "/type",
    view_func=views.store_type,
    methods=["POST"]
)

schedulings_bp.add_url_rule(
    "/type/<int:id>/delete",
    view_func=views.delete_type,
    methods=["POST"]
)

schedulings_bp.add_url_rule(
    "/type/<int:id>/update",
    view_func=views.edit_type,
    methods=["POST"]
)

schedulings_bp.add_url_rule(
    "/client",
    view_func=views.client_calendar,
    methods=["GET"]
)

schedulings_bp.add_url_rule(
    "/client/create",
    view_func=views.create_client_scheduling,
    methods=["POST"]
)

schedulings_bp.add_url_rule(
    "/client/<int:scheduling_id>/update",
    view_func=views.edit_scheduling,
    methods=["GET", "POST"]
)

schedulings_bp.add_url_rule(
    "/admin/dashboard",
    view_func=views.dashboard,
    methods=["GET"]
)
