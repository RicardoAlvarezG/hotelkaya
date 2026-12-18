import argparse
import json
import re
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INVENTORY_DIR = Path(__file__).resolve().parent
AWS_REGION = "us-east-1"

ENVIRONMENTS = ("dev", "qa", "prod")


def terraform_outputs(directory):
    result = subprocess.run(
        [
            "terraform",
            f"-chdir={directory}",
            "output",
            "-json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )

    outputs = json.loads(result.stdout)

    return {
        name: output["value"]
        for name, output in outputs.items()
    }


def build_inventory(environment, bootstrap, deployment, digest):
    if environment not in ENVIRONMENTS:
        raise ValueError("Ambiente no valido.")

    if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
        raise ValueError("Digest de imagen no valido.")

    repository = bootstrap["ecr_repository_url"]

    repository_pattern = (
        rf"([0-9]{{12}})\.dkr\.ecr\.{AWS_REGION}"
        r"\.amazonaws\.com/hotelkaya/app"
    )

    if not re.fullmatch(repository_pattern, repository):
        raise ValueError("Repositorio ECR no valido.")

    instance_id = deployment["instance_id"]

    if not re.fullmatch(
        r"i-(?:[a-f0-9]{8}|[a-f0-9]{17})",
        instance_id,
    ):
        raise ValueError("Identificador EC2 no valido.")

    host = {
        "ansible_host": instance_id,
        "ansible_connection": "amazon.aws.aws_ssm",
        "ansible_aws_ssm_instance_id": instance_id,
        "ansible_aws_ssm_region": AWS_REGION,
        "ansible_aws_ssm_bucket_name": (
            bootstrap["ansible_transfer_bucket"]
        ),
        "ansible_aws_ssm_bucket_sse_mode": "AES256",
        "ansible_python_interpreter": "/usr/bin/python3",
        "hotelkaya_environment": environment,
        "hotelkaya_aws_region": AWS_REGION,
        "hotelkaya_image": f"{repository}@{digest}",
        "hotelkaya_ecr_repository": repository,
        "hotelkaya_db_host": deployment["db_host"],
        "hotelkaya_db_port": deployment["db_port"],
        "hotelkaya_db_name": deployment["db_name"],
        "hotelkaya_db_secret_arn": deployment["db_secret_arn"],
        "hotelkaya_log_group": deployment["app_log_group"],
        "hotelkaya_notification_function": (
            deployment["notification_function_name"]
        ),
    }

    return {
        "all": {
            "children": {
                "hotelkaya": {
                    "hosts": {
                        f"hotelkaya-{environment}": host
                    }
                }
            }
        }
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generador de inventario HotelKaya."
    )

    parser.add_argument(
        "--environment",
        required=True,
        choices=ENVIRONMENTS,
    )

    parser.add_argument(
        "--image-digest",
        required=True,
    )

    args = parser.parse_args()

    try:
        bootstrap = terraform_outputs(
            PROJECT_ROOT / "infra" / "bootstrap"
        )

        deployment = terraform_outputs(
            PROJECT_ROOT
            / "infra"
            / "environments"
            / args.environment
        )

        inventory = build_inventory(
            args.environment,
            bootstrap,
            deployment,
            args.image_digest,
        )

    except (
        subprocess.CalledProcessError,
        FileNotFoundError,
        KeyError,
        ValueError,
    ) as error:
        parser.exit(
            1,
            f"No se pudo generar el inventario: "
            f"{type(error).__name__}\n",
        )

    output_dir = INVENTORY_DIR / "generated"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{args.environment}.json"

    output_file.write_text(
        json.dumps(inventory, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Inventario generado: {output_file}")


if __name__ == "__main__":
    main()