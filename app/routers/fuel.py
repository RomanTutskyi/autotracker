
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Car, FuelRecord
from app.schemas import FuelCreate, FuelResponse, FuelUpdate
from app.security import verify_api_key


router = APIRouter(
    prefix="/fuel",
    tags=["Fuel"],
    dependencies=[Depends(verify_api_key)],
    responses={401: {"description": "Unauthorized"}},
)


def get_fuel_or_404(fuel_id: int, db: Session) -> FuelRecord:
    record = db.get(FuelRecord, fuel_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Fuel record not found",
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
    response_model=FuelResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_fuel_record(
    fuel_data: FuelCreate,
    db: Session = Depends(get_db),
):
    car = validate_car(fuel_data.car_id, db)

    record = FuelRecord(**fuel_data.model_dump())
    db.add(record)

    if fuel_data.mileage > car.mileage:
        car.mileage = fuel_data.mileage

    db.commit()
    db.refresh(record)

    return record


@router.get("", response_model=list[FuelResponse])
def get_fuel_records(
    car_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(FuelRecord)

    if car_id is not None:
        query = query.filter(FuelRecord.car_id == car_id)

    return query.order_by(
        FuelRecord.date.desc(),
        FuelRecord.id.desc(),
    ).all()


@router.get("/{fuel_id}", response_model=FuelResponse)
def get_fuel_record(
    fuel_id: int,
    db: Session = Depends(get_db),
):
    return get_fuel_or_404(fuel_id, db)


@router.put("/{fuel_id}", response_model=FuelResponse)
def update_fuel_record(
    fuel_id: int,
    fuel_data: FuelUpdate,
    db: Session = Depends(get_db),
):
    record = get_fuel_or_404(fuel_id, db)
    car = validate_car(fuel_data.car_id, db)

    for field, value in fuel_data.model_dump().items():
        setattr(record, field, value)

    if fuel_data.mileage > car.mileage:
        car.mileage = fuel_data.mileage

    db.commit()
    db.refresh(record)

    return record


@router.delete(
    "/{fuel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_fuel_record(
    fuel_id: int,
    db: Session = Depends(get_db),
):
    record = get_fuel_or_404(fuel_id, db)

    db.delete(record)
    db.commit()
