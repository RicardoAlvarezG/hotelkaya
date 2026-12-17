from pathlib import Path

from flask import Flask
from dotenv import load_dotenv

from .health import health
from .db import db_check, init_db
from .routes.reservations import api
from .routes.web import web


def create_app():
    load_dotenv()

    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    app = Flask(
        __name__,
        template_folder=str(frontend_dir / "templates"),
        static_folder=str(frontend_dir / "static"),
        static_url_path="/static",
    )

    app.register_blueprint(health)
    app.register_blueprint(api)
    app.register_blueprint(web)

    app.cli.add_command(db_check)
    app.cli.add_command(init_db)

    return app