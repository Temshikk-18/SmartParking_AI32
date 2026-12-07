from mysite.db.models import User, ParkingTariff, ParkingSession
from sqladmin import ModelView

class UserView(ModelView, model=User):
    column_list = [User.id, User.full_name]

class ParkingTariffView(ModelView, model=ParkingTariff):
    column_list = [ParkingTariff.id, ParkingTariff.price_per_hour]

class ParkingSessionView(ModelView, model=ParkingSession):
    column_list = [ParkingSession.id, ParkingSession.car_number]