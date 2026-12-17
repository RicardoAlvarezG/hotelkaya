def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"HotelKaya" in response.data

    assert client.get("/static/css/styles.css").status_code == 200
    assert client.get("/static/js/reservations.js").status_code == 200