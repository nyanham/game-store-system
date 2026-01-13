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
    title: str
    description: Optional[str] = None
    price_cents: int = 0


class GameRead(BaseModel):
    id: int
    title: str
    description: Optional[str]
    price_cents: int
    owner_id: Optional[int]

    class Config:
        orm_mode = True
