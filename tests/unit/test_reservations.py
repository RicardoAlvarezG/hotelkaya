from uuid import UUID

from app.routes import reservations as routes


def test_list_rooms(client, monkeypatch):
    rooms = [{"id": 1, "number": "101"}]

    monkeypatch.setattr(
        routes,
        "list_rooms",
        lambda check_in, check_out: rooms,
    )

    response = client.get("/api/rooms")

    assert response.status_code == 200
    assert response.get_json() == rooms


def test_create_reservation(client, monkeypatch):
    payload = {"room_id": 1}
    reservation = {"confirmation_code": "test-code"}

    def fake_create(data):
        assert data == payload
        return reservation

    monkeypatch.setattr(
        routes,
        "create_reservation",
        fake_create,
    )

    response = client.post(
        "/api/reservations",
        json=payload,
    )

    assert response.status_code == 201
    assert response.get_json() == reservation


def test_invalid_reservation(client):
    response = client.post(
        "/api/reservations",
        json=[],
    )

    assert response.status_code == 400


def test_get_reservation(client, monkeypatch):
    code = UUID("12345678-1234-5678-1234-567812345678")
    reservation = {"confirmation_code": str(code)}

    def fake_get(received_code):
        assert received_code == code
        return reservation

    monkeypatch.setattr(
        routes,
        "get_reservation",
        fake_get,
    )

    response = client.get(f"/api/reservations/{code}")

    assert response.status_code == 200
    assert response.get_json() == reservation


def test_invalid_reservation_code(client):
    response = client.get("/api/reservations/invalid")

    assert response.status_code == 404