import unittest
from pathlib import Path
from runpy import run_path


generator = (
    Path(__file__).resolve().parents[1]
    / "inventory"
    / "generate.py"
)

build_inventory = run_path(generator)["build_inventory"]


BOOTSTRAP = {
    "ecr_repository_url": (
        "123456789012.dkr.ecr.us-east-1.amazonaws.com/hotelkaya/app"
    ),
    "ansible_transfer_bucket": "hotelkaya-test-transfer",
}

DEPLOYMENT = {
    "instance_id": "i-0123456789abcdef0",
    "db_host": "database.example.com",
    "db_port": 5432,
    "db_name": "hotelkaya",
    "db_secret_arn": "arn:aws:secretsmanager:us-east-1:123456789012:secret:test",
    "app_log_group": "/hotelkaya/test/app",
    "notification_function_name": "hotelkaya-test-notifications",
}

DIGEST = "sha256:" + "a" * 64


class TestInventory(unittest.TestCase):

    def test_valid_environments(self):
        for environment in ("dev", "qa", "prod"):
            with self.subTest(environment=environment):
                inventory = build_inventory(
                    environment,
                    BOOTSTRAP,
                    DEPLOYMENT,
                    DIGEST,
                )

                host = inventory["all"]["children"][
                    "hotelkaya"
                ]["hosts"][f"hotelkaya-{environment}"]

                self.assertEqual(
                    host["ansible_connection"],
                    "amazon.aws.aws_ssm",
                )

                self.assertEqual(
                    host["hotelkaya_environment"],
                    environment,
                )

                self.assertEqual(
                    host["hotelkaya_image"],
                    f"{BOOTSTRAP['ecr_repository_url']}@{DIGEST}",
                )

                self.assertNotIn(
                    "hotelkaya_db_password", host
                )

    def test_invalid_environment(self):
        with self.assertRaises(ValueError):
            build_inventory(
                "unknown", BOOTSTRAP, DEPLOYMENT, DIGEST
            )

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            build_inventory(
                "dev", BOOTSTRAP, DEPLOYMENT, "latest"
            )

    def test_invalid_repository(self):
        bootstrap = {
            **BOOTSTRAP,
            "ecr_repository_url": "invalid-repository",
        }

        with self.assertRaises(ValueError):
            build_inventory(
                "dev", bootstrap, DEPLOYMENT, DIGEST
            )

    def test_invalid_instance(self):
        deployment = {
            **DEPLOYMENT,
            "instance_id": "invalid-instance",
        }

        with self.assertRaises(ValueError):
            build_inventory(
                "dev", BOOTSTRAP, deployment, DIGEST
            )


if __name__ == "__main__":
    unittest.main()