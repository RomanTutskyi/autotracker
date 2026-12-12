
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CarBase(BaseModel):
    brand: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    year: int = Field(ge=1886, le=datetime.now().year + 1)
    license_plate: str = Field(min_length=1, max_length=20)
    mileage: int = Field(default=0, ge=0)

    model_config = ConfigDict(str_strip_whitespace=True)


class CarCreate(CarBase):
    pass


class CarUpdate(CarBase):
    pass


class CarResponse(CarBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FuelBase(BaseModel):
    car_id: int = Field(gt=0)
    date: date
    liters: Decimal = Field(
        gt=0, max_digits=8, decimal_places=2
    )
    price_per_liter: Decimal = Field(
        gt=0, max_digits=10, decimal_places=2
    )
    mileage: int = Field(ge=0)
    full_tank: bool = True


class FuelCreate(FuelBase):
    pass


class FuelUpdate(FuelBase):
    pass


class FuelResponse(FuelBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class MaintenanceBase(BaseModel):
    car_id: int = Field(gt=0)
    date: date
    service_type: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    cost: Decimal = Field(
        ge=0, max_digits=12, decimal_places=2
    )
    mileage: int = Field(ge=0)
    next_service_date: date | None = None
    next_service_mileage: int | None = Field(
        default=None, ge=0
    )

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_next_service(self):
        if (
            self.next_service_date is not None
            and self.next_service_date < self.date
        ):
            raise ValueError(
                "Next service date cannot precede service date"
            )

        if (
            self.next_service_mileage is not None
            and self.next_service_mileage < self.mileage
        ):
            raise ValueError(
                "Next service mileage cannot be lower than current mileage"
            )

        return self


class MaintenanceCreate(MaintenanceBase):
    pass


class MaintenanceUpdate(MaintenanceBase):
    pass


class MaintenanceResponse(MaintenanceBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
