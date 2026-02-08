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
