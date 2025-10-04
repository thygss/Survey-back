from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# Schemas de Usuário (já existentes)
class UserSignup(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Schemas de Evento (adicionar esses)
class EventCreate(BaseModel):
    title: str
    description: str
    date: datetime


class EventOut(BaseModel):
    id: int
    title: str
    description: str
    date: datetime

    class Config:
        from_attributes = True
