from pydantic import Field
from sqlmodel import SQLModel
from typing import Optional


class Resize(SQLModel):
    max_width: int = Field(gt= 0)
    max_height: int = Field(gt= 0)

class Crop(SQLModel):
    left: int = Field(gt= 0)
    top: int = Field(gt= 0)
    right: int = Field(gt= 0)
    bottom: int = Field(gt= 0)

class Rotate(SQLModel):
    position: int = Field(gt= 0)

class Flip(SQLModel):
    side: str

class Filter(SQLModel):
    grayscale: bool = False
    sepia: bool = False

class Watermark(SQLModel):
    logo_key: str


class TransformOptions(SQLModel):
    resize: Optional[Resize] = None
    crop: Optional[Crop] = None
    rotate: Optional[Rotate] = None
    flip: Optional[Flip] = None
    filter: Optional[Filter] = None
    watermark: Optional[Watermark] = None
class TransformParams(SQLModel):
    transformations: TransformOptions