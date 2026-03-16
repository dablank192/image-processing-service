from fastapi import HTTPException, status
from sqlmodel import select
from app.db.session import SessionDep
from app.models import model
from app.utils import helpers
from app.db import storage


class Image:

    def __init__(self, db: SessionDep):
        self.db = db

    def create_img(self, file, user_id: int):
        file_name = helpers.get_file_name(file)
        file_format = helpers.get_content_type(file)

        img_to_cloud = storage.upload_image(file, file_format) #YOU GET STORAGE KEY AS A RETURN VALUE FROM THIS
        get_img_url = storage.get_img_url(img_to_cloud)

        new_img = model.Image(url= get_img_url, file_name= file_name, format= file_format, storage_key= img_to_cloud, user_id= user_id)

        self.db.add(new_img)
        self.db.commit()
        self.db.refresh(new_img)

        return new_img
    
    def get_img_metadata(self, id: int):
        img = self.db.get(model.Image, id)

        if not img:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        return img

    def get_og_img(self, id: int): #RETURN ORIGINAL IMAGE.PNG
        img = self.db.get(model.Image, id)

        if not img:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        
        get_img = storage.get_cloud_image(img.storage_key)

        return get_img
    
    def list_img(self):
        query = select(model.Image)
        get_all = self.db.exec(query)

        if not get_all:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")
        return get_all
    
    def delete_image(self, id: str):
        record = self.db.get(model.Image, id)

        if not record:
            raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Image not found")

        if record.storage_key:
            try:
                storage.s3_client.delete_object(Bucket= storage.MINIO_BUCKET_NAME, Key= record.storage_key)
            except Exception as e:
                print(f"Error {e} occur")

        self.db.delete(record)
        self.db.commit()
        
        return {"message": "Image delete successfully"}