from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from app.schemas.schema import ImageOut
from app.repo.img_repo import Image
from app.core.security import get_current_user
from app.utils.helpers import FileFormat
from typing import List
import io


router = APIRouter(prefix= "/api/v1", tags= ["Image"])

@router.get("/image/{id}/data", response_model= ImageOut)
def get_img_data(id: str, img: Image = Depends(), current_user= Depends(get_current_user)):
    get_img = img.get_img_metadata(id= id)

    return get_img

@router.get("/image/{id}/img")
def get_img(id: str, img: Image = Depends(), current_user = Depends(get_current_user)):
    get_img = img.get_og_img(id= id)
    format_type = get_img.format if get_img.format else "PNG"
    img_to_byte = io.BytesIO()

    get_img.save(img_to_byte, format= "JPEG")
    img_to_byte.seek(0)

    return StreamingResponse(img_to_byte, media_type= f"image/{format_type.lower()}")
                             
@router.get("/image/all", response_model= List[ImageOut])
def list_all(img: Image = Depends(), current_user = Depends(get_current_user)):
    list_img = img.list_img()

    return list_img

@router.post("/image/upload",response_model= ImageOut)
def upload_image(file: FileFormat, current_user = Depends(get_current_user), img: Image = Depends()):
    upload_img = img.create_img(file= file, user_id= current_user.id)
    return upload_img

@router.delete("/image/{id}/delete", status_code= status.HTTP_202_ACCEPTED)
def delete_image(id: str, current_user = Depends(get_current_user), img: Image = Depends()):
    del_img = img.delete_image(id= id)

    return del_img