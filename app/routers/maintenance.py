
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Car, MaintenanceRecord
from app.schemas import (
    MaintenanceCreate,
    MaintenanceResponse,
    MaintenanceUpdate,
)
from app.security import verify_api_key


router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"],
    dependencies=[Depends(verify_api_key)],
    responses={401: {"description": "Unauthorized"}},
)


def get_maintenance_or_404(
    maintenance_id: int,
    db: Session,
) -> MaintenanceRecord:
    record = db.get(MaintenanceRecord, maintenance_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance record not found",
        )

    return record


def validate_car(car_id: int, db: Session) -> Car:
    car = db.get(Car, car_id)

    if car is None:
        raise HTTPException(
            status_code=404,
            detail="Car not found",
        )

    return car


@router.post(
    "",
    response_model=MaintenanceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_maintenance_record(
    maintenance_data: MaintenanceCreate,
    db: Session = Depends(get_db),
):
    car = validate_car(maintenance_data.car_id, db)

    record = MaintenanceRecord(
        **maintenance_data.model_dump()
    )

    db.add(record)

    if maintenance_data.mileage > car.mileage:
        car.mileage = maintenance_data.mileage

    db.commit()
    db.refresh(record)

    return record


@router.get("", response_model=list[MaintenanceResponse])
def get_maintenance_records(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(MaintenanceRecord)

    if car_id is not None:
        query = query.filter(
            MaintenanceRecord.car_id == car_id
        )

    return query.order_by(
        MaintenanceRecord.date.desc(),
        MaintenanceRecord.id.desc(),
    ).all()


@router.get(
    "/{maintenance_id}",
    response_model=MaintenanceResponse,
)
def get_maintenance_record(
    maintenance_id: int,
    db: Session = Depends(get_db),
):
    return get_maintenance_or_404(maintenance_id, db)


@router.put(
    "/{maintenance_id}",
    response_model=MaintenanceResponse,
)
def update_maintenance_record(
    maintenance_id: int,
    maintenance_data: MaintenanceUpdate,
    db: Session = Depends(get_db),
):
    record = get_maintenance_or_404(maintenance_id, db)
    car = validate_car(maintenance_data.car_id, db)

    for field, value in maintenance_data.model_dump().items():
        setattr(record, field, value)

    if maintenance_data.mileage > car.mileage:
        car.mileage = maintenance_data.mileage

    db.commit()
    db.refresh(record)

    return record


@router.delete(
    "/{maintenance_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_maintenance_record(
    maintenance_id: int,
    db: Session = Depends(get_db),
):
    record = get_maintenance_or_404(maintenance_id, db)

    db.delete(record)
    db.commit()
