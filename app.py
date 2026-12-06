from dotenv import load_dotenv
from flask import Flask
from db import init_db

from auth import auth_bp
from checker import checker_bp
from main import main_bp
from attempts import attempts_bp
from settings import settings_bp

load_dotenv()

app = Flask(__name__)

app.secret_key = "2eac1c3db2332edc5c58cd0e7fb8503ab12d80637ff4f5262fe95e809a1a88d9"

app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(checker_bp)
app.register_blueprint(attempts_bp)
app.register_blueprint(settings_bp)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)


