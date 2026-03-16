from fastapi import HTTPException, status
from sqlmodel import select
from app.db.session import SessionDep
from app.models import model
from app.db import storage
from app.schemas import transform_schema
from app.db.storage import get_img_url, s3_client, SUPABASE_S3_BUCKET_NAME



class ProcessedImage:

    def __init__(self, db: SessionDep):
        self.db = db

    def create_img(self, image_id, params: transform_schema.TransformOptions):
        query = select(model.Image).where(model.Image.id == image_id)
        get_img_id = self.db.exec(query).first()
        if not get_img_id:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        add_img = model.ImageTransform(transformation_params= params.model_dump(), img_id= image_id, status= "processing")

        self.db.add(add_img)
        self.db.commit()
        self.db.refresh(add_img)

        return add_img
    

    def create_img_cloud(self, file, format: str, tranformation_id: int): #THIS METHOD IS FOR THE CELERY WORKERS, DONT TOUCH

        upload_img = storage.upload_processed(file, content_type= format) #GET STORAGE KEY

        add_img = self.db.get(model.ImageTransform, tranformation_id)

        if add_img:
            add_img.storage_key = upload_img
            add_img.format = format
            add_img.status = "completed"

        self.db.commit()
        self.db.refresh(add_img)

        return upload_img
    
    def get_processed(self, id: int): #GET IMAGE FROM IMAGE PROCESS TABLE
        get_img = self.db.get(model.ImageTransform, id)

        if not get_img:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        return get_img
    
    def list_processed(self): #GET ALL IMAGE FROM IMAGE PROCESS TABLE
        query = select(model.ImageTransform)
        get_all = self.db.exec(query)

        if not get_all:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        return get_all
    
    def check_status(self, transformation_id: str):
        record = self.db.get(model.ImageTransform, transformation_id)

        if not record:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        if record.status == "processing":
            return {
            "task_id": record.id,
            "status": record.status,
            "message": "Image is processing"
        }

        if record.status == "failed":
            return {
            "task_id": record.id,
            "status": record.status,
            "message": "Some error occur, please try again"
        }

        elif record.status == "completed":
            to_url = get_img_url(record.storage_key)
            public_url = to_url.replace("my-minio", "localhost")

            return {
            "task_id": record.id,
            "status": record.status,
            "message": "Success!",
            "result": {
                "url": public_url,
                "format": record.format
            }
        }
    
    def delete_image(self, transformation_id: int):
        record = self.db.get(model.ImageTransform, transformation_id)

        if not record:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")

        if record.storage_key:
            try:
                s3_client.delete_object(Bucket= SUPABASE_S3_BUCKET_NAME, Key= record.storage_key)
            except Exception as e:
                print(f"Error {e} occur")

        self.db.delete(record)
        self.db.commit()
        
        return {"message": "Image delete successfully"}