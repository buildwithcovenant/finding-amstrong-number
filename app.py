from dotenv import load_dotenv
from flask import Flask
from db import init_db
import os

from auth import auth_bp
from checker import checker_bp
from main import main_bp
from attempts import attempts_bp
from settings import settings_bp

load_dotenv()

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY") or os.environ.get("FLASK_SECRET_KEY")
if not app.secret_key:
    app.secret_key = "development-only-change-me"

app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(checker_bp)
app.register_blueprint(attempts_bp)
app.register_blueprint(settings_bp)

init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true", "yes"))


