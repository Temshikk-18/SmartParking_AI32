from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from sqlalchemy.orm import Session

from mysite.config import (
    ACCESS_EXPIRE_TOKEN,
    ALGORITHM,
    REFRESH_EXPIRE_TOKEN,
    SECRET_KEY,
)
from mysite.db.database import SessionLocal
from mysite.db.models import RefreshToken, User
from mysite.db.schema import LoginSchema, RegisterSchema

auth_router = APIRouter(prefix='/auth', tags=['Authorization'])
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


async def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except UnknownHashError:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta if expires_delta else timedelta(minutes=15)
    )
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    return create_access_token(
        data=data,
        expires_delta=timedelta(days=REFRESH_EXPIRE_TOKEN),
    )


@auth_router.post('/register', response_model=dict)
async def register(user_data: RegisterSchema, db: Session = Depends(get_db)):
    email = user_data.email.strip().lower()
    user_db = db.query(User).filter(User.email == email).first()
    if user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='mynday account bar!',
        )

    hash_password = get_password_hash(user_data.password)
    user = User(
        full_name=user_data.full_name,
        email=email,
        password=hash_password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {'message': 'Ийгиликтуу регистрация болдунуз!'}


@auth_router.post('/login', response_model=dict)
async def login(user_data: LoginSchema, db: Session = Depends(get_db)):
    email = user_data.email.strip().lower()
    user_db = db.query(User).filter(User.email == email).first()
    if not user_db or not verify_password(user_data.password, user_db.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='registration bolunuz!',
        )

    access_token = create_access_token(
        {'sub': user_db.email},
        expires_delta=timedelta(minutes=ACCESS_EXPIRE_TOKEN),
    )
    refresh_token = create_refresh_token({'sub': user_db.email})

    token_db = RefreshToken(token=refresh_token, user_id=user_db.id)
    db.add(token_db)
    db.commit()
    db.refresh(token_db)

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'type': 'bearer',
    }


@auth_router.post('/logout', response_model=dict)
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    refresh_db = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not refresh_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Refresh token tabylgan jok!',
        )

    db.delete(refresh_db)
    db.commit()
    return {'message': 'success logout'}


@auth_router.post('/access_generate', response_model=dict)
async def generate_access(refresh_token: str, db: Session = Depends(get_db)):
    refresh_db = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not refresh_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Refresh token tabylgan jok!',
        )

    access_token = create_access_token(
        {'sub': str(refresh_db.user_id)},
        expires_delta=timedelta(minutes=ACCESS_EXPIRE_TOKEN),
    )
    return {
        'access_token': access_token,
        'type': 'bearer',
    }