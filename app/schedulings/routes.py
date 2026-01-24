from flask import Blueprint

schedulings_bp = Blueprint(
    'schedulings',
    __name__,
    url_prefix='/schedulings'
)

@schedulings_bp.route('/')
def index():
    return 'Agendamentos'
