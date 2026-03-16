from fastapi import APIRouter
from app.api.endpoint import image_task, image, user


api_router = APIRouter()

api_router.include_router(user.router)
api_router.include_router(image.router)
api_router.include_router(image_task.router)

