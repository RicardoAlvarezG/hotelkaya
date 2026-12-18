import json
from unittest.mock import Mock
from uuid import UUID

from botocore.exceptions import ClientError

from app.services import notifications


RESERVATION_ID = UUID(
    "12345678-1234-5678-1234-567812345678"
)


def test_notification_disabled(monkeypatch):
    monkeypatch.delenv(
        "NOTIFICATION_FUNCTION_NAME", raising=False
    )

    client_factory = Mock()

    monkeypatch.setattr(
        notifications.boto3, "client", client_factory
    )

    result = notifications.notify_reservation_created(
        RESERVATION_ID
    )

    assert result is False
    client_factory.assert_not_called()


def test_notification_accepted(monkeypatch):
    monkeypatch.setenv(
        "NOTIFICATION_FUNCTION_NAME", "hotelkaya-dev-notifications"
    )

    client = Mock()
    client.invoke.return_value = {"StatusCode": 202}

    monkeypatch.setattr(
        notifications.boto3, "client", Mock(return_value=client)
    )

    result = notifications.notify_reservation_created(
        RESERVATION_ID
    )

    assert result is True
    client.invoke.assert_called_once()

    arguments = client.invoke.call_args.kwargs

    assert arguments["FunctionName"] == (
        "hotelkaya-dev-notifications"
    )
    assert arguments["InvocationType"] == "Event"
    assert json.loads(arguments["Payload"]) == {
        "reservation_id": str(RESERVATION_ID)
    }


def test_notification_aws_error(monkeypatch):
    monkeypatch.setenv(
        "NOTIFICATION_FUNCTION_NAME", "hotelkaya-dev-notifications"
    )

    client = Mock()
    client.invoke.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDeniedException",
                "Message": "Permission denied",
            }
        },
        "Invoke",
    )

    monkeypatch.setattr(
        notifications.boto3, "client", Mock(return_value=client)
    )

    result = notifications.notify_reservation_created(
        RESERVATION_ID
    )

    assert result is False


def test_notification_unexpected_status(monkeypatch):
    monkeypatch.setenv(
        "NOTIFICATION_FUNCTION_NAME", "hotelkaya-dev-notifications"
    )

    client = Mock()
    client.invoke.return_value = {"StatusCode": 500}

    monkeypatch.setattr(
        notifications.boto3, "client", Mock(return_value=client)
    )

    result = notifications.notify_reservation_created(
        RESERVATION_ID
    )

    assert result is False