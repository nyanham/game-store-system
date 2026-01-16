from pydantic import BaseModel, EmailStr
from typing import Optional


class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class UserRead(BaseModel):
    id: int
    username: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    class Config:
        orm_mode = True


class GameCreate(BaseModel):
    appid: Optional[int] = None
    title: str
    description: Optional[str] = None
    release_date: Optional[str] = None
    price_cents: int = 0
    genres: Optional[str] = None
    categories: Optional[str] = None
    developer: Optional[str] = None
    publisher: Optional[str] = None
    recommendations: Optional[int] = 0


class GameRead(BaseModel):
    appid: int
    title: str
    description: Optional[str]
    release_date: Optional[str]
    price_cents: int
    genres: Optional[str]
    categories: Optional[str]
    developer: Optional[str]
    publisher: Optional[str]
    recommendations: Optional[int]
    owner_id: Optional[int]

    class Config:
        orm_mode = True
