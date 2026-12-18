from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, Mock
from uuid import UUID

import pytest
from botocore.exceptions import ClientError
from psycopg.errors import ExclusionViolation

from app.services import notifications, reservations


@pytest.fixture
def reservation_data(monkeypatch):
    reservation = {
        "confirmation_code": UUID(
            "12345678-1234-5678-1234-567812345678"
        ),
        "total_price": Decimal("100.00"),
    }

    payload = {
        "room_id": 1,
        "guest_count": 1,
        "guest_name": "Huesped de prueba",
        "guest_email": "prueba@example.com",
        "check_in": (
            date.today() + timedelta(days=2)
        ).isoformat(),
        "check_out": (
            date.today() + timedelta(days=3)
        ).isoformat(),
    }

    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.__exit__.return_value = False

    room_cursor = Mock()
    room_cursor.fetchone.return_value = {
        "capacity": 2,
        "price_per_night": Decimal("100.00"),
    }

    reservation_cursor = Mock()
    reservation_cursor.fetchone.return_value = reservation

    connection.execute.side_effect = [
        room_cursor,
        reservation_cursor,
    ]

    monkeypatch.setattr(
        reservations,
        "get_connection",
        lambda: connection,
    )

    return payload, reservation, connection


@pytest.mark.parametrize("aws_error", [False, True])
def test_reservation_after_commit(
    monkeypatch, reservation_data, aws_error
):
    payload, reservation, connection = reservation_data

    monkeypatch.setenv(
        "NOTIFICATION_FUNCTION_NAME",
        "hotelkaya-dev-notifications",
    )

    client = Mock()

    def invoke(**kwargs):
        connection.__exit__.assert_called_once_with(
            None, None, None
        )

        if aws_error:
            raise ClientError(
                {
                    "Error": {
                        "Code": "AccessDeniedException",
                        "Message": "Permission denied",
                    }
                },
                "Invoke",
            )

        return {"StatusCode": 202}

    client.invoke.side_effect = invoke

    monkeypatch.setattr(
        notifications.boto3,
        "client",
        Mock(return_value=client),
    )

    result = reservations.create_reservation(payload)

    assert result == reservation
    client.invoke.assert_called_once()


def test_failed_transaction_does_not_notify(
    monkeypatch, reservation_data
):
    payload, _, connection = reservation_data

    connection.__exit__.side_effect = ExclusionViolation(
        "Reservation conflict"
    )

    notify = Mock()

    monkeypatch.setattr(
        reservations,
        "notify_reservation_created",
        notify,
    )

    with pytest.raises(reservations.ReservationError) as error:
        reservations.create_reservation(payload)

    assert error.value.status == 409
    notify.assert_not_called()