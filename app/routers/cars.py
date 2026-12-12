
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Car
from app.schemas import CarCreate, CarResponse, CarUpdate
from app.security import verify_api_key


router = APIRouter(
    prefix="/cars",
    tags=["Cars"],
    dependencies=[Depends(verify_api_key)],
    responses={401: {"description": "Unauthorized"}},
)


def get_car_or_404(car_id: int, db: Session) -> Car:
    car = db.get(Car, car_id)

    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Car not found",
        )

    return car


@router.post(
    "",
    response_model=CarResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_car(
    car_data: CarCreate,
    db: Session = Depends(get_db),
):
    car = Car(**car_data.model_dump())
    db.add(car)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A car with this license plate already exists",
        )

    db.refresh(car)

    return car


@router.get("", response_model=list[CarResponse])
def get_cars(db: Session = Depends(get_db)):
    return db.query(Car).order_by(Car.id).all()


@router.get("/{car_id}", response_model=CarResponse)
def get_car(
    car_id: int,
    db: Session = Depends(get_db),
):
    return get_car_or_404(car_id, db)


@router.put("/{car_id}", response_model=CarResponse)
def update_car(
    car_id: int,
    car_data: CarUpdate,
    db: Session = Depends(get_db),
):
    car = get_car_or_404(car_id, db)

    for field, value in car_data.model_dump().items():
        setattr(car, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A car with this license plate already exists",
        )

    db.refresh(car)

    return car


@router.delete(
    "/{car_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_car(
    car_id: int,
    db: Session = Depends(get_db),
):
    car = get_car_or_404(car_id, db)

    db.delete(car)
    db.commit()
