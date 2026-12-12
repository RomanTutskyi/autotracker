
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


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

