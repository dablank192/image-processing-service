from typing import List
from fastapi import APIRouter, Depends, status
from app.repo.after_img_repo import ProcessedImage
from app.core.security import get_current_user
from app.service.worker import transform_img
from app.schemas.transform_schema import TransformParams
from app.schemas.schema import TransformedImageOut
from app.main import limiter
from fastapi import Request


router = APIRouter(prefix= "/api/v1", tags= ["Image Tasks"])

@router.post("/image/{og_image_id}/task/upload")
@limiter.limit("5/minutes")
def task_request(og_image_id: str, request: Request, payload: TransformParams, current_user = Depends(get_current_user), img: ProcessedImage = Depends()):
    add_img = img.create_img(og_image_id, params= payload)

    transform_img.delay(str(add_img.id))

    return {
        "message": "Request is now in queue",
        "task_id": add_img.id,
        "status": "processing"
    }

@router.post("/image/{transformation_id}/task/status", response_model= None)
def task_status(transformation_id: str, img: ProcessedImage = Depends(), current_user = Depends(get_current_user)):
    check_img_status = img.check_status(transformation_id= transformation_id)

    return check_img_status

@router.get("/image/{transformation_id}/processed", response_model= TransformedImageOut)
def get_processed_data(transformation_id: str, img: ProcessedImage = Depends(), current_user = Depends(get_current_user)):
    get_img = img.get_processed(id= transformation_id)

    return get_img

@router.get("/image/processed/all", response_model= List[TransformedImageOut])
def list_all(img: ProcessedImage = Depends(), current_user = Depends(get_current_user)):
    list_img = img.list_processed()

    return list_img

@router.delete("/image/processed/{transformation_id}/delete", status_code= status.HTTP_202_ACCEPTED)
def delete_img(transformation_id: str, img: ProcessedImage = Depends(), current_user = Depends(get_current_user)):
    del_img = img.delete_image(transformation_id= transformation_id)

    return del_img