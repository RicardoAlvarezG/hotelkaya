from flask import Blueprint, jsonify, request

from ..services.reservations import (
    ReservationError,
    list_rooms,
    create_reservation,
    get_reservation,
)

api = Blueprint("reservations", __name__, url_prefix="/api")


@api.errorhandler(ReservationError)
def handle_reservation_error(error):
    return jsonify(error=str(error)), error.status


@api.get("/rooms")
def rooms():
    return jsonify(list_rooms(
        request.args.get("check_in"),
        request.args.get("check_out"),
    ))


@api.post("/reservations")
def reserve():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="Datos invalidos."), 400

    return jsonify(create_reservation(data)), 201


@api.get("/reservations/<uuid:code>")
def reservation_detail(code):
    return jsonify(get_reservation(code))