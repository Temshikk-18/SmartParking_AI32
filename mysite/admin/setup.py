from .views import UserView, ParkingTariffView, ParkingSessionView

from fastapi import FastAPI
from sqladmin import Admin
from mysite.db.database import engine

def setup(app: FastAPI):
    admin = Admin(app, engine=engine)
    admin.add_view(UserView)
    admin.add_view(ParkingTariffView)
    admin.add_view(ParkingSessionView)