from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from pydantic import EmailStr
from typing import Any, List, Optional
from app.utils.helpers import generate_username
import uuid


class Image(SQLModel, table = True):

    id: uuid.UUID = Field(default_factory= uuid.uuid4, primary_key = True)
    user_id: int | None = Field(default= None, foreign_key= "user.id", index= True)
    file_name: str | None
    url: str | None
    storage_key: str | None
    format: str | None
    width: int | None
    height: int | None
    created_at: datetime = Field(default_factory= datetime.now)

    user: Optional["User"] = Relationship(back_populates= "image")
    img_trans: List["ImageTransform"] = Relationship(back_populates= "image")


class ImageTransform(SQLModel, table = True):

    id: uuid.UUID = Field(default_factory= uuid.uuid4, primary_key= True)
    img_id: uuid.UUID = Field(foreign_key= "image.id", index= True)
    transformation_params: dict[str, Any] = Field(sa_column= Column(JSON))
    storage_key: str | None = Field(default= None)
    format: str | None = Field(default= None)
    status: str | None
    created_at: datetime = Field(default_factory= datetime.now)

    image: Optional["Image"] = Relationship(back_populates= "img_trans")


class User(SQLModel, table= True):

    id: int | None = Field(default = None, primary_key= True, index = True)
    email: EmailStr | None
    username: str | None = Field(index= True, default_factory= generate_username)
    password: str = Field(default= None)
    created_at: datetime = Field(default_factory= datetime.now)

    image: List["Image"] = Relationship(back_populates= "user")