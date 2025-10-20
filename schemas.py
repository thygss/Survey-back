from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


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


# Schemas de Photo
class PhotoUploadResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    content_type: str
    uploaded_at: datetime
    face_detected: bool
    face_count: int

    class Config:
        from_attributes = True


class PhotoOut(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    content_type: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


# Schemas de Face Match
class FaceMatchRequest(BaseModel):
    photo1_id: int
    photo2_id: int
    threshold: Optional[float] = 0.6


class FaceMatchResponse(BaseModel):
    photo1_id: int
    photo2_id: int
    similarity_score: float
    is_match: bool
    threshold_used: float
    confidence: str

    class Config:
        from_attributes = True


class FaceEncodingOut(BaseModel):
    id: int
    photo_id: int
    confidence: Optional[float]
    face_location: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
