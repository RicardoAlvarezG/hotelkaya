import base64
import json

import subprocess
import tempfile
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


CONFIG_FILE = Path("/etc/hotelkaya/config.json")
RUNTIME_DIR = Path("/run/hotelkaya")
ENV_FILE = RUNTIME_DIR / "app.env"
CA_FILE = "/etc/hotelkaya/rds-ca.pem"


def load_config():
    return json.loads(
        CONFIG_FILE.read_text(encoding="utf-8")
    )


def pull_image(config, session):
    registry = config["ecr_repository"].split("/")[0]

    ecr = session.client("ecr")
    response = ecr.get_authorization_token()

    authorization = next(
        item
        for item in response["authorizationData"]
        if item["proxyEndpoint"] == f"https://{registry}"
    )

    token = base64.b64decode(
        authorization["authorizationToken"]
    ).decode("utf-8")

    username, password = token.split(":", 1)

    with tempfile.TemporaryDirectory(
        prefix="docker-",
        dir=RUNTIME_DIR,
    ) as docker_config:

        subprocess.run(
            [
                "docker",
                "--config", docker_config,
                "login",
                "--username", username,
                "--password-stdin",
                registry,
            ],
            input=password + "\n",
            text=True,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        subprocess.run(
            [
                "docker",
                "--config", docker_config,
                "pull",
                config["image"],
            ],
            check=True,
        )


def configure_environment(config, session):
    secrets = session.client("secretsmanager")

    response = secrets.get_secret_value(
        SecretId=config["db_secret_arn"]
    )

    secret = json.loads(response["SecretString"])

    variables = {
        "DB_HOST": config["db_host"],
        "DB_PORT": config["db_port"],
        "DB_NAME": config["db_name"],
        "DB_USER": secret["username"],
        "DB_PASSWORD": secret["password"],
        "DB_SSLMODE": "verify-full",
        "PGSSLROOTCERT": CA_FILE,
        "AWS_REGION": config["aws_region"],
        "NOTIFICATION_FUNCTION_NAME": (
            config["notification_function"]
        ),
    }

    lines = []

    for key, value in variables.items():
        value = str(value)

        if any(char in value for char in ("\n", "\r", "\0")):
            raise ValueError(
                "Variable de entorno no valida."
            )

        lines.append(f"{key}={value}")

    temporary = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            dir=RUNTIME_DIR,
            encoding="utf-8",
            delete=False,
        ) as file:
            temporary = Path(file.name)
            file.write("\n".join(lines) + "\n")

        temporary.chmod(0o600)
        temporary.replace(ENV_FILE)

    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def initialize_database(config):
    subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "--env-file", str(ENV_FILE),
            "--mount",
            f"type=bind,source={CA_FILE},target={CA_FILE},readonly",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges:true",
            config["image"],
            "flask",
            "--app", "app",
            "init-db",
        ],
        check=True,
    )


def main():
    stage = "configuracion"

    try:
        config = load_config()

        session = boto3.Session(
            region_name=config["aws_region"]
        )

        stage = "descarga de imagen"
        print("Descargando imagen de ECR...", flush=True)
        pull_image(config, session)

        stage = "configuracion de credenciales"
        configure_environment(config, session)

        stage = "inicializacion de PostgreSQL"
        print("Inicializando PostgreSQL...", flush=True)
        initialize_database(config)

        print(
            "Preparacion completada correctamente.",
            flush=True,
        )

    except (
        BotoCoreError,
        ClientError,
        subprocess.CalledProcessError,
        OSError,
        ValueError,
        KeyError,
        StopIteration,
    ) as error:
        ENV_FILE.unlink(missing_ok=True)

        raise SystemExit(
            f"Error en {stage}: {type(error).__name__}"
        ) from None


if __name__ == "__main__":
    main()