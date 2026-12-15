
import os

from flask import Flask

from attempts import attempts_bp
from auth import auth_bp
from checker import checker_bp
from db import init_db
from main import main_bp
from settings_routes import settings_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-change-this-secret")

    init_db()

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(attempts_bp)
    app.register_blueprint(checker_bp)
    app.register_blueprint(settings_bp)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true", "yes"))