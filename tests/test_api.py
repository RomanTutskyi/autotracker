
def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_version(client):
    response = client.get("/version")

    assert response.status_code == 200
    assert "version" in response.json()
    assert "git_commit" in response.json()


def test_missing_api_key(client):
    response = client.get("/cars")

    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/cars",
        headers={"X-API-Key": "invalid"},
    )

    assert response.status_code == 401


def test_valid_api_key(client, headers):
    response = client.get(
        "/auth/check",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["authenticated"] is True


def test_create_car(car):
    assert car["brand"] == "Volkswagen"
    assert car["mileage"] == 100000


def test_list_cars(client, headers, car):
    response = client.get("/cars", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_car(client, headers, car):
    response = client.get(
        f"/cars/{car['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == car["id"]


def test_update_car(client, headers, car):
    response = client.put(
        f"/cars/{car['id']}",
        headers=headers,
        json={
            "brand": "Volkswagen",
            "model": "Passat B8",
            "year": 2018,
            "license_plate": "PYTEST001",
            "mileage": 105000,
        },
    )

    assert response.status_code == 200
    assert response.json()["mileage"] == 105000


def test_delete_car(client, headers, car):
    response = client.delete(
        f"/cars/{car['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/cars/{car['id']}",
        headers=headers,
    )

    assert response.status_code == 404


def test_duplicate_license_plate(client, headers, car):
    response = client.post(
        "/cars",
        headers=headers,
        json={
            "brand": "BMW",
            "model": "320d",
            "year": 2020,
            "license_plate": "PYTEST001",
            "mileage": 50000,
        },
    )

    assert response.status_code == 409


def test_invalid_car_data(client, headers):
    response = client.post(
        "/cars",
        headers=headers,
        json={
            "brand": "BMW",
            "model": "320d",
            "year": 2020,
            "license_plate": "INVALID",
            "mileage": -100,
        },
    )

    assert response.status_code == 422


def test_dashboard(client):
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert "AutoTracker" in response.text


def test_static_files(client):
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


def test_process_time_header(client):
    response = client.get("/health")

    assert "X-Process-Time" in response.headers
    assert float(response.headers["X-Process-Time"]) >= 0
