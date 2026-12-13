
from datetime import date, timedelta
from decimal import Decimal

from app.routers import currency
from app.services.nbu import NBUServiceError
from app.services.rate_limit import rate_limiter


def create_fuel(client, headers, car, **changes):
    data = {
        "car_id": car["id"],
        "date": "2026-12-01",
        "liters": 40,
        "price_per_liter": 60,
        "mileage": 100500,
        "full_tank": True,
    }

    data.update(changes)

    response = client.post(
        "/fuel",
        headers=headers,
        json=data,
    )

    assert response.status_code == 201

    return response.json()


def create_maintenance(client, headers, car, **changes):
    data = {
        "car_id": car["id"],
        "date": date.today().isoformat(),
        "service_type": "Oil change",
        "description": "Oil and filter replacement",
        "cost": 4500,
        "mileage": 100500,
        "next_service_mileage": 110500,
    }

    data.update(changes)

    response = client.post(
        "/maintenance",
        headers=headers,
        json=data,
    )

    assert response.status_code == 201

    return response.json()


# Fuel tracking tests

def test_create_fuel(client, headers, car):
    fuel = create_fuel(client, headers, car)

    assert Decimal(str(fuel["liters"])) == Decimal("40")

    response = client.get(
        f"/cars/{car['id']}",
        headers=headers,
    )

    assert response.json()["mileage"] == 100500


def test_list_fuel(client, headers, car):
    create_fuel(client, headers, car)

    response = client.get(
        f"/fuel?car_id={car['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_fuel(client, headers, car):
    fuel = create_fuel(client, headers, car)

    data = {
        "car_id": car["id"],
        "date": "2026-12-01",
        "liters": 45,
        "price_per_liter": 60,
        "mileage": 100500,
        "full_tank": True,
    }

    response = client.put(
        f"/fuel/{fuel['id']}",
        headers=headers,
        json=data,
    )

    assert response.status_code == 200
    assert Decimal(str(response.json()["liters"])) == 45


def test_delete_fuel(client, headers, car):
    fuel = create_fuel(client, headers, car)

    response = client.delete(
        f"/fuel/{fuel['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/fuel/{fuel['id']}",
        headers=headers,
    )

    assert response.status_code == 404


def test_invalid_fuel(client, headers, car):
    response = client.post(
        "/fuel",
        headers=headers,
        json={
            "car_id": car["id"],
            "date": "2026-12-01",
            "liters": -10,
            "price_per_liter": 60,
            "mileage": 100000,
            "full_tank": True,
        },
    )

    assert response.status_code == 422


# Maintenance tests

def test_create_maintenance(client, headers, car):
    record = create_maintenance(client, headers, car)

    assert record["service_type"] == "Oil change"
    assert Decimal(str(record["cost"])) == 4500


def test_list_maintenance(client, headers, car):
    create_maintenance(client, headers, car)

    response = client.get(
        "/maintenance",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_maintenance(client, headers, car):
    record = create_maintenance(client, headers, car)

    data = {
        "car_id": car["id"],
        "date": date.today().isoformat(),
        "service_type": "Oil change",
        "description": "Updated service",
        "cost": 5000,
        "mileage": 100500,
        "next_service_mileage": 110500,
    }

    response = client.put(
        f"/maintenance/{record['id']}",
        headers=headers,
        json=data,
    )

    assert response.status_code == 200
    assert Decimal(str(response.json()["cost"])) == 5000


def test_delete_maintenance(client, headers, car):
    record = create_maintenance(client, headers, car)

    response = client.delete(
        f"/maintenance/{record['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/maintenance/{record['id']}",
        headers=headers,
    )

    assert response.status_code == 404


def test_invalid_maintenance(client, headers, car):
    response = client.post(
        "/maintenance",
        headers=headers,
        json={
            "car_id": car["id"],
            "date": date.today().isoformat(),
            "service_type": "Test",
            "cost": 100,
            "mileage": 100500,
            "next_service_mileage": 90000,
        },
    )

    assert response.status_code == 422


# Statistics tests

def test_expense_statistics(client, headers, car):
    create_fuel(client, headers, car)
    create_maintenance(client, headers, car)

    response = client.get(
        f"/statistics/expenses?car_id={car['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["fuel_expenses"] == 2400
    assert data["maintenance_expenses"] == 4500
    assert data["total_expenses"] == 6900


def test_fuel_consumption(client, headers, car):
    create_fuel(
        client, headers, car,
        mileage=100000,
        date="2026-12-01",
        liters=40,
    )

    create_fuel(
        client, headers, car,
        mileage=100300,
        date="2026-12-05",
        liters=20,
        full_tank=False,
    )

    create_fuel(
        client, headers, car,
        mileage=100600,
        date="2026-12-12",
        liters=25,
    )

    response = client.get(
        "/statistics/consumption",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["average_consumption"] == 7.5
    assert data["total_distance_km"] == 600
    assert data["completed_intervals"] == 1


def test_mileage_statistics(client, headers, car):
    create_fuel(
        client, headers, car,
        mileage=100000,
    )

    create_fuel(
        client, headers, car,
        mileage=100500,
    )

    response = client.get(
        "/statistics/mileage",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_recorded_distance_km"] == 500


# Maintenance reminder tests

def test_upcoming_reminder(client, headers, car):
    create_maintenance(
        client, headers, car,
        next_service_date=(
            date.today() + timedelta(days=365)
        ).isoformat(),
        next_service_mileage=110500,
    )

    response = client.get(
        "/reminders",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["upcoming"] == 1


def test_due_and_overdue_reminders(client, headers, car):
    create_maintenance(
        client, headers, car,
        service_type="Air filter",
        mileage=100000,
        next_service_mileage=100900,
    )

    create_maintenance(
        client, headers, car,
        service_type="Brake fluid",
        mileage=100500,
        next_service_mileage=100500,
    )

    response = client.get(
        "/reminders",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["due_soon"] == 1
    assert data["overdue"] == 1


# NBU API tests

async def mock_exchange_rates():
    return {
        "USD": {
            "currency": "USD",
            "name": "US Dollar",
            "rate": Decimal("45.00"),
            "date": "12.12.2026",
        },
        "EUR": {
            "currency": "EUR",
            "name": "Euro",
            "rate": Decimal("50.00"),
            "date": "12.12.2026",
        },
    }


def test_currency_rates(client, headers, monkeypatch):
    monkeypatch.setattr(
        currency,
        "get_exchange_rates",
        mock_exchange_rates,
    )

    response = client.get(
        "/currency/rates",
        headers=headers,
    )

    assert response.status_code == 200
    assert "USD" in response.json()["rates"]
    assert "EUR" in response.json()["rates"]


def test_currency_conversion(client, headers, monkeypatch):
    monkeypatch.setattr(
        currency,
        "get_exchange_rates",
        mock_exchange_rates,
    )

    response = client.get(
        "/currency/convert?amount=1000&currency=EUR",
        headers=headers,
    )

    assert response.status_code == 200

    assert Decimal(
        str(response.json()["converted_amount"])
    ) == Decimal("20.00")


def test_currency_service_unavailable(
    client, headers, monkeypatch
):
    async def unavailable():
        raise NBUServiceError("NBU API is unavailable")

    monkeypatch.setattr(
        currency,
        "get_exchange_rates",
        unavailable,
    )

    response = client.get(
        "/currency/rates",
        headers=headers,
    )

    assert response.status_code == 503


# Rate limiting tests

def test_rate_limit(client, headers, monkeypatch):
    monkeypatch.setattr(rate_limiter, "limit", 3)

    for _ in range(3):
        response = client.get(
            "/auth/check",
            headers=headers,
        )

        assert response.status_code == 200

    response = client.get(
        "/auth/check",
        headers=headers,
    )

    assert response.status_code == 429
    assert "Retry-After" in response.headers


def test_public_endpoints_after_rate_limit(
    client, headers, monkeypatch
):
    monkeypatch.setattr(rate_limiter, "limit", 1)

    assert client.get(
        "/auth/check",
        headers=headers,
    ).status_code == 200

    assert client.get(
        "/auth/check",
        headers=headers,
    ).status_code == 429

    assert client.get("/health").status_code == 200
    assert client.get("/version").status_code == 200
    assert client.get("/docs").status_code == 200
