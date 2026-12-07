from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


from mysite.db.database import SessionLocal
from mysite.db.models import ParkingTariff, User
from mysite.db.schema import ParkingTariffSchema


tariff_router = APIRouter(
    prefix='/tariff',
    tags=['Parking Tariff'],

)


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@tariff_router.post('/create', response_model=ParkingTariffSchema)
async def create(
        data: ParkingTariffSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends()
):
    tariff_db = ParkingTariff(
        price_per_hour=data.price_per_hour,
        created_by_id=current_user.id,
    )

    db.add(tariff_db)
    db.commit()
    db.refresh(tariff_db)

    return tariff_db


@tariff_router.get('/list', response_model=list[ParkingTariffSchema])
async def list(db: Session = Depends(get_db)):
    tariff_db = db.query(ParkingTariff).all()

    return tariff_db


@tariff_router.get('/detail/{tariff_id}', response_model=ParkingTariffSchema)
async def detail(tariff_id: int, db: Session = Depends(get_db)):
    tariff_db = db.query(ParkingTariff).filter(ParkingTariff.id == tariff_id).first()

    if not tariff_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Tariff jok eken!')

    return tariff_db


@tariff_router.put('/update/{tariff_id}', response_model=ParkingTariffSchema)
async def update(tariff_id: int, data: ParkingTariffSchema, db: Session = Depends(get_db)):
    tariff_db = db.query(ParkingTariff).filter(ParkingTariff.id == tariff_id).first()

    if not tariff_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Tariff jok eken!')

    for key, value in data.dict().items():
        setattr(tariff_db, key, value)

    db.commit()
    db.refresh(tariff_db)

    return tariff_db


@tariff_router.delete('/delete/{tariff_id}', response_model=dict)
async def delete(tariff_id: int, db: Session = Depends(get_db)):
    tariff_db = db.query(ParkingTariff).filter(ParkingTariff.id == tariff_id).first()

    if not tariff_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Tariff jok eken!')

    try:
        db.delete(tariff_db)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Bul tarif sessiyalarda koldonuluuda!')

    return {'status': 'Ийгиликтуу очурулду'}