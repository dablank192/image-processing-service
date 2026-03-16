from celery import Celery
from app.models import model
from app.db import storage, session, database
from app.service.img_service import ImageTransform
from app.repo.after_img_repo import ProcessedImage
from app.core.config import settings
import logging


BROKER_URL = settings.broker_url
celery_app = Celery(
    "image_tasks",
    broker=f"{BROKER_URL}"
)


@celery_app.task(name= "process_images")
def transform_img(transformation_id: int):
    with session.Session(database.engine) as db:
        record = db.get(model.ImageTransform, transformation_id)

        if not record or record.status != "processing":
            return "Task Invalid"
        
        try:
            img_info = db.get(model.Image, record.img_id)
            img = storage.get_cloud_image(img_info.storage_key)

            if not img:
                raise Exception("Can't get image from cloud")

            processor = ImageTransform(Image= img, params= record.transformation_params)

            new_img, img_format = processor.process_all()

            processed_img = ProcessedImage(db= db)
            processed_img.create_img_cloud(file= new_img, format= img_format, tranformation_id= transformation_id)


        except Exception as e:
            record.status = "failed"
            db.commit()
            
            logging.error(f"Task Failed with error: {str(e)}")
            raise e