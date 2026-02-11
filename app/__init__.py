from flask import Flask
from .database import db
from flask_migrate import Migrate
import os

migrate = Migrate()

def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )

    app.config['SECRET_KEY'] = 'chave-secreta'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///barbershop.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config["UPLOAD_FOLDER"] = os.path.join(
        app.static_folder,
        "uploads/profiles"
    )
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2MB

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .auth.routes import auth_bp
    from .users.routes import users_bp
    from .schedulings.routes import schedulings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(schedulings_bp)

    @app.route("/")
    def index():
        from flask import redirect, url_for
        return redirect(url_for("auth.login"))

    return app
