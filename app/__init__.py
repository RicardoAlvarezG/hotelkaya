from flask import Flask
from dotenv import load_dotenv

from .health import health
from .db import db_check, init_db
from .routes.reservations import api


def create_app():
    load_dotenv()

    app = Flask(__name__)

    app.register_blueprint(health)
    app.register_blueprint(api)

    app.cli.add_command(db_check)
    app.cli.add_command(init_db)

    return app