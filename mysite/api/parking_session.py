from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime
import math

from mysite.db.database import SessionLocal
from mysite.db.models import ParkingSession, ParkingTariff
from mysite.db.schema import ParkingSessionSchema


session_router = APIRouter(prefix='/session', tags=['Parking Session'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@session_router.post('/create', response_model=ParkingSessionSchema)
async def create(data: ParkingSessionSchema, db: Session = Depends(get_db)):

    tariff_db = db.query(ParkingTariff).filter(
        ParkingTariff.id == data.tariff_id
    ).first()

    if not tariff_db:
        raise HTTPException(status_code=404, detail='Tariff jok eken!')

    session_db = ParkingSession(**data.dict())

    db.add(session_db)
    db.commit()
    db.refresh(session_db)

    return session_db


@session_router.get('/list', response_model=ParkingSessionSchema)
async def list(db: Session = Depends(get_db)):

    session_db = db.query(ParkingSession).all()

    return session_db


@session_router.get('/detail/{session_id}', response_model=ParkingSessionSchema)
async def detail(session_id: int, db: Session = Depends(get_db)):

    session_db = db.query(ParkingSession).filter(
        ParkingSession.id == session_id
    ).first()

    if not session_db:
        raise HTTPException(status_code=404, detail='Session jok eken!')

    return session_db


@session_router.put('/update/{session_id}', response_model=ParkingSessionSchema)
async def update(session_id: int, data: ParkingSessionSchema, db: Session = Depends(get_db)):

    session_db = db.query(ParkingSession).filter(
        ParkingSession.id == session_id
    ).first()

    if not session_db:
        raise HTTPException(status_code=404, detail='Session jok eken!')

    for key, value in data.dict().items():
        setattr(session_db, key, value)

    db.commit()
    db.refresh(session_db)

    return session_db


@session_router.post('/checkout/{session_id}', response_model=ParkingSessionSchema)
async def checkout(session_id: int, db: Session = Depends(get_db)):

    session_db = db.query(ParkingSession).filter(
        ParkingSession.id == session_id
    ).first()

    if not session_db:
        raise HTTPException(status_code=404, detail='Session jok eken!')

    if session_db.exit_time:
        raise HTTPException(status_code=400, detail='Car already exited!')

    tariff_db = db.query(ParkingTariff).filter(
        ParkingTariff.id == session_db.tariff_id
    ).first()

    session_db.exit_time = datetime.utcnow()

    hours = (session_db.exit_time - session_db.entry_time).total_seconds() / 3600

    session_db.total_price = math.ceil(hours) * tariff_db.price_per_hour

    db.commit()
    db.refresh(session_db)

    return session_db


@session_router.delete('/delete/{session_id}', response_model=dict)
async def delete(session_id: int, db: Session = Depends(get_db)):

    session_db = db.query(ParkingSession).filter(
        ParkingSession.id == session_id
    ).first()

    if not session_db:
        raise HTTPException(status_code=404, detail='Session jok eken!')

    db.delete(session_db)
    db.commit()

    return {'status': 'Ийгиликтуу очурулду'}