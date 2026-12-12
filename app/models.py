
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str] = mapped_column(String(100))
    model: Mapped[str] = mapped_column(String(100))
    year: Mapped[int] = mapped_column(Integer)
    license_plate: Mapped[str] = mapped_column(
        String(20), unique=True
    )
    mileage: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
    )

    fuel_records: Mapped[list["FuelRecord"]] = relationship(
        back_populates="car",
        cascade="all, delete-orphan",
    )

    maintenance_records: Mapped[list["MaintenanceRecord"]] = relationship(
        back_populates="car",
        cascade="all, delete-orphan",
    )


class FuelRecord(Base):
    __tablename__ = "fuel_records"

    id: Mapped[int] = mapped_column(primary_key=True)

    car_id: Mapped[int] = mapped_column(
        ForeignKey("cars.id", ondelete="CASCADE"),
        index=True,
    )

    date: Mapped[date] = mapped_column(Date)
    liters: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    price_per_liter: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    mileage: Mapped[int] = mapped_column(Integer)
    full_tank: Mapped[bool] = mapped_column(Boolean, default=True)

    car: Mapped["Car"] = relationship(
        back_populates="fuel_records"
    )


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id: Mapped[int] = mapped_column(primary_key=True)

    car_id: Mapped[int] = mapped_column(
        ForeignKey("cars.id", ondelete="CASCADE"),
        index=True,
    )

    date: Mapped[date] = mapped_column(Date)
    service_type: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    mileage: Mapped[int] = mapped_column(Integer)

    next_service_date: Mapped[date | None] = mapped_column(
        Date, nullable=True
    )

    next_service_mileage: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    car: Mapped["Car"] = relationship(
        back_populates="maintenance_records"
    )
