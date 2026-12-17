import os

import click
import psycopg
from psycopg.rows import dict_row
from pathlib import Path


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        sslmode=os.getenv("DB_SSLMODE", "prefer"),
        connect_timeout=5,
        row_factory=dict_row,
    )


@click.command("db-check")
def db_check():
    with get_connection() as connection:
        result = connection.execute("SELECT 1 AS ok").fetchone()

        if result["ok"] == 1:
            click.echo("Conexion con PostgreSQL exitosa.")

@click.command("init-db")
def init_db():
    schema_path = Path(__file__).resolve().parent / "schema.sql"
    schema = schema_path.read_text(encoding="utf-8")

    with get_connection() as connection:
        connection.execute(schema, prepare=False)

    click.echo("Base de datos inicializada correctamente.")
