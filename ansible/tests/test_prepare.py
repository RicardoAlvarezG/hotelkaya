import base64
import importlib.util
import json
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "roles"
    / "deployment"
    / "files"
    / "prepare.py"
)

spec = importlib.util.spec_from_file_location(
    "prepare", SCRIPT
)
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class TestPrepare(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)

        self.runtime = Path(temporary.name)
        self.env_file = self.runtime / "app.env"

        patcher = patch.multiple(
            prepare,
            RUNTIME_DIR=self.runtime,
            ENV_FILE=self.env_file,
        )

        patcher.start()
        self.addCleanup(patcher.stop)

        self.repository = (
            "123456789012.dkr.ecr.us-east-1.amazonaws.com"
            "/hotelkaya/app"
        )

        self.config = {
            "aws_region": "us-east-1",
            "ecr_repository": self.repository,
            "image": self.repository + "@sha256:" + "a" * 64,
            "db_host": "database.example.com",
            "db_port": 5432,
            "db_name": "hotelkaya",
            "db_secret_arn": "test-secret",
            "notification_function": "hotelkaya-dev-notifications",
        }

        self.session = Mock()

    def test_pull_image(self):
        registry = self.repository.split("/")[0]

        token = base64.b64encode(
            b"AWS:test-token"
        ).decode("ascii")

        self.session.client.return_value.get_authorization_token.return_value = {
            "authorizationData": [
                {
                    "proxyEndpoint": f"https://{registry}",
                    "authorizationToken": token,
                }
            ]
        }

        with patch.object(prepare.subprocess, "run") as run:
            prepare.pull_image(self.config, self.session)

        self.assertEqual(run.call_count, 2)

        login = run.call_args_list[0]
        pull = run.call_args_list[1]

        self.assertIn("--password-stdin", login.args[0])
        self.assertNotIn("test-token", login.args[0])
        self.assertEqual(login.kwargs["input"], "test-token\n")

        self.assertIn("pull", pull.args[0])
        self.assertIn(self.config["image"], pull.args[0])

        docker_config = Path(login.args[0][2])
        self.assertFalse(docker_config.exists())

    def test_configure_environment(self):
        self.session.client.return_value.get_secret_value.return_value = {
            "SecretString": json.dumps({
                "username": "test-user",
                "password": "test-password",
            })
        }

        prepare.configure_environment(
            self.config,
            self.session,
        )

        content = self.env_file.read_text(encoding="utf-8")

        self.assertIn("DB_USER=test-user\n", content)
        self.assertIn("DB_PASSWORD=test-password\n", content)
        self.assertIn("DB_SSLMODE=verify-full\n", content)
        self.assertIn("PGSSLROOTCERT=", content)

        self.assertEqual(
            stat.S_IMODE(self.env_file.stat().st_mode),
            0o600,
        )

        self.session.client.return_value.get_secret_value.assert_called_once_with(
            SecretId=self.config["db_secret_arn"]
        )

    def test_invalid_environment_value(self):
        self.session.client.return_value.get_secret_value.return_value = {
            "SecretString": json.dumps({
                "username": "test-user",
                "password": "invalid\nINJECTED=value",
            })
        }

        with self.assertRaises(ValueError):
            prepare.configure_environment(
                self.config,
                self.session,
            )

        self.assertFalse(self.env_file.exists())

    def test_initialize_database(self):
        with patch.object(prepare.subprocess, "run") as run:
            prepare.initialize_database(self.config)

        run.assert_called_once()

        command = run.call_args.args[0]

        self.assertIn("--env-file", command)
        self.assertIn(str(self.env_file), command)
        self.assertIn(self.config["image"], command)
        self.assertIn("init-db", command)
        self.assertIn("ALL", command)
        self.assertIn("no-new-privileges:true", command)

        self.assertTrue(run.call_args.kwargs["check"])

    def test_failure_removes_credentials(self):
        self.env_file.write_text(
            "DB_PASSWORD=test-password\n",
            encoding="utf-8",
        )

        error = subprocess.CalledProcessError(
            1, ["docker", "pull"]
        )

        with (
            patch.object(
                prepare, "load_config",
                return_value=self.config,
            ),
            patch.object(
                prepare.boto3, "Session",
                return_value=self.session,
            ),
            patch.object(
                prepare, "pull_image",
                side_effect=error,
            ),
            patch.object(
                prepare, "initialize_database",
            ) as initialize,
        ):
            with self.assertRaises(SystemExit) as result:
                prepare.main()

        self.assertFalse(self.env_file.exists())
        self.assertIn("CalledProcessError", str(result.exception))
        initialize.assert_not_called()


if __name__ == "__main__":
    unittest.main()