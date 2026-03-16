from fastapi import Depends, UploadFile, HTTPException, status
from typing import Annotated
import uuid
from pwdlib import PasswordHash


# VERIFY IMAGE FORMAT
def check_img_format(file: UploadFile):
    format = file.content_type.startswith("image/")

    if not format:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail= "Image's format invalid")
    
    return file

FileFormat = Annotated[UploadFile, Depends(check_img_format)]


#GENERATE USERNAME
def generate_username():
    random_id = uuid.uuid4().hex[:8]

    return f"user{random_id}"


#VERIFY AND HASH PASSWORD
password_hash = PasswordHash.recommended()

def get_hashed_password(password):
    return password_hash.hash(password)

def verify_hashed_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


#GET FILE'S NAME
def get_file_name(file: UploadFile):
    file_name = file.filename

    return file_name


#GET FILE CONTENT TYPE
def get_content_type(file: UploadFile):
    
    return file.content_type
