from pydantic import BaseModel
from mysite.db.models import UserRole

class UserSchema(BaseModel):
    full_name: str
    email: str
    role: UserRole
    is_active: bool


class RegisterSchema(BaseModel):
    full_name: str
    email: str
    password: str
    role: UserRole = UserRole.client


class LoginSchema(BaseModel):
    email: str
    password: str


class ParkingTariffSchema(BaseModel):
    price_per_hour: int
    created_by_id: int


class ParkingSessionSchema(BaseModel):
    car_number: str
    tariff_id: int
