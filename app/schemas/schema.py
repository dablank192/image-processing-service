from sqlmodel import SQLModel
from datetime import datetime
from pydantic import EmailStr, BaseModel
from typing import Any, Optional
import uuid


class ImageOut(SQLModel):
    id: uuid.UUID
    user_id: int
    storage_key: Optional[str] = None
    format: Optional[str] = None
    created_at: datetime

class TransformedImageOut(SQLModel):
    id: uuid.UUID
    img_id: uuid.UUID
    format: Optional[str] = None
    storage_key: Optional[str] = None
    transformation_params: dict[str, Any]
    created_at: datetime

class UserBase(SQLModel):
    email: EmailStr
    password: str

class UserOut(SQLModel): #RESPONSE
    id: int
    username: str


class Token(BaseModel):
    access_token: str
    token_bearer: str

class TokenData(BaseModel):
    id: Optional[int] = None


