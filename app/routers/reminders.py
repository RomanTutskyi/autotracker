
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Car, MaintenanceRecord
from app.security import verify_api_key


router = APIRouter(
    prefix="/reminders",
    tags=["Reminders"],
    dependencies=[Depends(verify_api_key)],
    responses={401: {"description": "Unauthorized"}},
)


@router.get("")
def get_reminders(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Car)

    if car_id is not None:
        query = query.filter(Car.id == car_id)

    cars = query.order_by(Car.id).all()

    if car_id is not None and not cars:
        raise HTTPException(
            status_code=404,
            detail="Car not found",
        )

    today = date.today()
    reminders = []

    for car in cars:
        records = db.query(MaintenanceRecord).filter(
            MaintenanceRecord.car_id == car.id
        ).order_by(
            MaintenanceRecord.date.desc(),
            MaintenanceRecord.mileage.desc(),
            MaintenanceRecord.id.desc(),
        ).all()

        processed_services = set()

        for record in records:
            service_key = record.service_type.strip().lower()

            if service_key in processed_services:
                continue

            processed_services.add(service_key)

            if (
                record.next_service_date is None
                and record.next_service_mileage is None
            ):
                continue

            days_remaining = None
            kilometers_remaining = None

            if record.next_service_date is not None:
                days_remaining = (
                    record.next_service_date - today
                ).days

            if record.next_service_mileage is not None:
                kilometers_remaining = (
                    record.next_service_mileage - car.mileage
                )

            overdue = (
                days_remaining is not None
                and days_remaining <= 0
            ) or (
                kilometers_remaining is not None
                and kilometers_remaining <= 0
            )

            due_soon = (
                days_remaining is not None
                and days_remaining <= 30
            ) or (
                kilometers_remaining is not None
                and kilometers_remaining <= 1000
            )

            if overdue:
                reminder_status = "overdue"
            elif due_soon:
                reminder_status = "due_soon"
            else:
                reminder_status = "upcoming"

            reminders.append({
                "car_id": car.id,
                "brand": car.brand,
                "model": car.model,
                "service_type": record.service_type,
                "last_service_date": record.date,
                "current_mileage": car.mileage,
                "next_service_date": record.next_service_date,
                "next_service_mileage": record.next_service_mileage,
                "days_remaining": days_remaining,
                "kilometers_remaining": kilometers_remaining,
                "status": reminder_status,
            })

    status_priority = {
        "overdue": 0,
        "due_soon": 1,
        "upcoming": 2,
    }

    reminders.sort(
        key=lambda reminder: status_priority[
            reminder["status"]
        ]
    )

    return {
        "total_reminders": len(reminders),
        "overdue": sum(
            item["status"] == "overdue"
            for item in reminders
        ),
        "due_soon": sum(
            item["status"] == "due_soon"
            for item in reminders
        ),
        "upcoming": sum(
            item["status"] == "upcoming"
            for item in reminders
        ),
        "reminders": reminders,
    }
