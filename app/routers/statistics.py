
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Car, FuelRecord, MaintenanceRecord
from app.security import verify_api_key


router = APIRouter(
    prefix="/statistics",
    tags=["Statistics"],
    dependencies=[Depends(verify_api_key)],
    responses={401: {"description": "Unauthorized"}},
)


def get_selected_cars(
    db: Session,
    car_id: int | None = None,
):
    if car_id is not None:
        car = db.get(Car, car_id)

        if car is None:
            raise HTTPException(
                status_code=404,
                detail="Car not found",
            )

        return [car]

    return db.query(Car).order_by(Car.id).all()


@router.get("/expenses")
def get_expenses(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    cars = get_selected_cars(db, car_id)

    fuel_cost = Decimal("0")
    maintenance_cost = Decimal("0")
    fuel_count = 0
    maintenance_count = 0

    for car in cars:
        fuel_records = db.query(FuelRecord).filter(
            FuelRecord.car_id == car.id
        ).all()

        maintenance_records = db.query(
            MaintenanceRecord
        ).filter(
            MaintenanceRecord.car_id == car.id
        ).all()

        fuel_cost += sum(
            (record.liters * record.price_per_liter
             for record in fuel_records),
            Decimal("0"),
        )

        maintenance_cost += sum(
            (record.cost for record in maintenance_records),
            Decimal("0"),
        )

        fuel_count += len(fuel_records)
        maintenance_count += len(maintenance_records)

    return {
        "car_id": car_id,
        "currency": "UAH",
        "fuel_expenses": float(round(fuel_cost, 2)),
        "maintenance_expenses": float(
            round(maintenance_cost, 2)
        ),
        "total_expenses": float(
            round(fuel_cost + maintenance_cost, 2)
        ),
        "fuel_records_count": fuel_count,
        "maintenance_records_count": maintenance_count,
    }


@router.get("/consumption")
def get_consumption(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    cars = get_selected_cars(db, car_id)

    total_liters = Decimal("0")
    total_distance = 0
    completed_intervals = 0

    for car in cars:
        records = db.query(FuelRecord).filter(
            FuelRecord.car_id == car.id
        ).order_by(
            FuelRecord.date,
            FuelRecord.mileage,
            FuelRecord.id,
        ).all()

        start_mileage = None
        accumulated_liters = Decimal("0")

        for record in records:
            if start_mileage is None:
                if record.full_tank:
                    start_mileage = record.mileage

                continue

            accumulated_liters += record.liters

            if record.full_tank:
                distance = record.mileage - start_mileage

                if distance > 0:
                    total_liters += accumulated_liters
                    total_distance += distance
                    completed_intervals += 1

                start_mileage = record.mileage
                accumulated_liters = Decimal("0")

    average_consumption = None

    if total_distance > 0:
        average_consumption = float(
            round(
                total_liters / Decimal(total_distance) * 100,
                2,
            )
        )

    return {
        "car_id": car_id,
        "total_fuel_liters": float(round(total_liters, 2)),
        "total_distance_km": total_distance,
        "average_consumption": average_consumption,
        "completed_intervals": completed_intervals,
        "unit": "L/100 km",
    }


@router.get("/mileage")
def get_mileage(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    cars = get_selected_cars(db, car_id)

    result = []
    total_distance = 0

    for car in cars:
        fuel_records = db.query(FuelRecord).filter(
            FuelRecord.car_id == car.id
        ).all()

        maintenance_records = db.query(
            MaintenanceRecord
        ).filter(
            MaintenanceRecord.car_id == car.id
        ).all()

        mileage_values = [car.mileage]

        mileage_values.extend(
            record.mileage for record in fuel_records
        )

        mileage_values.extend(
            record.mileage for record in maintenance_records
        )

        minimum_mileage = min(mileage_values)
        maximum_mileage = max(mileage_values)

        distance = maximum_mileage - minimum_mileage
        total_distance += distance

        result.append({
            "car_id": car.id,
            "brand": car.brand,
            "model": car.model,
            "current_mileage": car.mileage,
            "minimum_recorded_mileage": minimum_mileage,
            "maximum_recorded_mileage": maximum_mileage,
            "recorded_distance_km": distance,
        })

    return {
        "car_id": car_id,
        "total_recorded_distance_km": total_distance,
        "cars": result,
    }
