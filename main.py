from fastapi import FastAPI
from mysite.api import user_profile, auth, parking_session, parking_tarif
from mysite.admin.setup import setup


parking_app = FastAPI(title='FastAPI SmartParking')
setup(parking_app)

parking_app.include_router(auth.auth_router)
parking_app.include_router(user_profile.user_router)
parking_app.include_router(parking_tarif.tariff_router)
parking_app.include_router(parking_session.session_router)