import re
from datetime import date, datetime, timedelta, timezone

from psycopg.errors import ExclusionViolation

from ..db import get_connection
from .notifications import notify_reservation_created


class ReservationError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def validate_dates(check_in, check_out):
    try:
        start = date.fromisoformat(check_in)
        end = date.fromisoformat(check_out)
    except (ValueError, TypeError):
        raise ReservationError("Fechas invalidas.")

    today = datetime.now(
        timezone(timedelta(hours=-5))
    ).date()

    if start < today or end <= start:
        raise ReservationError("El rango de fechas no es valido.")

    return start, end


def list_rooms(check_in=None, check_out=None):
    with get_connection() as connection:
        if check_in is None and check_out is None:
            return connection.execute(
                "SELECT * FROM rooms ORDER BY room_number"
            ).fetchall()

        start, end = validate_dates(check_in, check_out)

        return connection.execute(
            """
            SELECT * FROM rooms
            WHERE NOT EXISTS (
                SELECT 1 FROM reservations
                WHERE reservations.room_id = rooms.id
                AND reservations.check_in < %s
                AND reservations.check_out > %s
            )
            ORDER BY room_number
            """,
            (end, start),
        ).fetchall()


def create_reservation(data):
    room_id = data.get("room_id")
    guest_count = data.get("guest_count")
    guest_name = data.get("guest_name")
    guest_email = data.get("guest_email")

    if type(room_id) is not int or room_id < 1:
        raise ReservationError("Habitacion invalida.")

    if type(guest_count) is not int or guest_count < 1:
        raise ReservationError("Cantidad de huespedes invalida.")

    if not isinstance(guest_name, str):
        raise ReservationError("Nombre invalido.")

    guest_name = guest_name.strip()

    if not guest_name or len(guest_name) > 120:
        raise ReservationError("Nombre invalido.")

    if not isinstance(guest_email, str):
        raise ReservationError("Correo invalido.")

    guest_email = guest_email.strip()

    if len(guest_email) > 150 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", guest_email
    ):
        raise ReservationError("Correo invalido.")

    start, end = validate_dates(
        data.get("check_in"),
        data.get("check_out"),
    )

    try:
        with get_connection() as connection:
            room = connection.execute(
                "SELECT * FROM rooms WHERE id = %s",
                (room_id,),
            ).fetchone()

            if room is None:
                raise ReservationError("Habitacion no encontrada.", 404)

            if guest_count > room["capacity"]:
                raise ReservationError("Capacidad excedida.")

            total = room["price_per_night"] * (end - start).days

            reservation = connection.execute(
                """
                INSERT INTO reservations (
                    room_id, guest_name, guest_email,
                    guest_count, check_in, check_out, total_price
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING confirmation_code, total_price
                """,
                (
                    room_id, guest_name, guest_email,
                    guest_count, start, end, total,
                ),
            ).fetchone()

    except ExclusionViolation:
        raise ReservationError(
            "La habitacion no esta disponible en esas fechas.",
            409,
            )

    notify_reservation_created(
        reservation["confirmation_code"]
    )

    return reservation


def get_reservation(code):
    with get_connection() as connection:
        reservation = connection.execute(
            """
            SELECT r.confirmation_code, r.check_in,
                   r.check_out, r.guest_count, r.total_price,
                   h.room_number, h.room_type
            FROM reservations r
            JOIN rooms h ON h.id = r.room_id
            WHERE r.confirmation_code = %s
            """,
            (code,),
        ).fetchone()

    if reservation is None:
        raise ReservationError("Reserva no encontrada.", 404)

    reservation["check_in"] = reservation["check_in"].isoformat()
    reservation["check_out"] = reservation["check_out"].isoformat()

    return reservation