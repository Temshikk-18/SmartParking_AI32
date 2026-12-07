from datetime import datetime, date
from enum import Enum as PyEnum
from sqlalchemy import Boolean, Date, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from mysite.db.database import Base


class UserRole(PyEnum):
    admin = "admin"
    manager = "manager"
    client = "client"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.client)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


    tariffs = relationship("ParkingTariff", back_populates="creator")
    refresh_token: Mapped[list["RefreshToken"]] = relationship(
        "RefreshToken", back_populates="user", cascade="all, delete-orphan")


class ParkingTariff(Base):
    __tablename__ = "parking_tariffs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    price_per_hour: Mapped[int] = mapped_column(Integer)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(Date, default=date.today())

    creator = relationship("User", back_populates="tariffs")
    sessions = relationship("ParkingSession", back_populates="tariff")


class ParkingSession(Base):
    __tablename__ = "parking_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    car_number: Mapped[str] = mapped_column(String(20))
    tariff_id: Mapped[int] = mapped_column(ForeignKey("parking_tariffs.id"))
    entry_time: Mapped[datetime] = mapped_column(Date, default=date.today())
    exit_time: Mapped[datetime | None] = mapped_column(Date, nullable=True)
    total_price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(Date, default=date.today())

    tariff = relationship("ParkingTariff", back_populates="sessions")


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    token: Mapped[str] = mapped_column(String, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))

    user: Mapped['User'] = relationship('User', back_populates='refresh_token')