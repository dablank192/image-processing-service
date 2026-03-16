import io
import boto3
from botocore.exceptions import ClientError
from botocore.client import Config
from mypy_boto3_s3 import S3Client
import uuid
from PIL import Image
from app.core.config import settings


SUPABASE_S3_ENDPOINT= settings.supabase_s3_endpoint
SUPABASE_S3_ACCESS_KEY= settings.supabase_s3_access_key
SUPABASE_S3_SECRET_KEY= settings.supabase_s3_secret_key
SUPABASE_S3_BUCKET_NAME= settings.supabase_s3_bucket_name
SUPABASE_S3_REGION = settings.supabase_s3_region


s3_client: S3Client = boto3.client(
    "s3",
    endpoint_url= SUPABASE_S3_ENDPOINT,
    aws_access_key_id = SUPABASE_S3_ACCESS_KEY,
    aws_secret_access_key = SUPABASE_S3_SECRET_KEY,
    region_name = SUPABASE_S3_REGION,
    config=Config(signature_version='s3v4')
)


#CREATE BUCKET (IF NOT ALREADY HAVE ONE) FUNCTION
def bucket():
    
    try:
        s3_client.head_bucket(Bucket= SUPABASE_S3_BUCKET_NAME)

    except ClientError as e:
        s3_client.create_bucket(Bucket= SUPABASE_S3_BUCKET_NAME)
        print(f"Successfully created bucket: {SUPABASE_S3_BUCKET_NAME}")


#UPLOAD IMAGE TO CLOUD AND GET A STORAGE KEY
def upload_image(file, content_type: str):
    
    rand = uuid.uuid4().hex[:8]
    unique_name = f"file_img{rand}"

    storage_key = f"uploads/{unique_name}"

    try:
        s3_client.upload_fileobj(file.file, Bucket= SUPABASE_S3_BUCKET_NAME, Key= storage_key, ExtraArgs= {"ContentType": content_type})
    
        return storage_key
    
    except ClientError as e:
        print(f"Error:{e.response['Error']}while try uploading file")


#UPLOAD LOGO TO CLOUD AND GET A STORAGE KEY
def upload_logo(file, content_type: str):
    
    rand = uuid.uuid4().hex[:8]
    unique_name = f"logo_img{rand}"

    storage_key = f"uploads/logo/{unique_name}"

    try:
        s3_client.upload_fileobj(file, Bucket= SUPABASE_S3_BUCKET_NAME, Key= storage_key, ExtraArgs= {"ContentType": content_type})
    
        return storage_key
    
    except ClientError as e:
        print("Error while try uploading file")


#UPLOAD PROCESSED IMAGE TO CLOUD
def upload_processed(file, content_type: str):
    rand = uuid.uuid4().hex[:8]
    unique_name = f"file_img{rand}"

    storage_key = f"variants/{unique_name}"

    file_obj = io.BytesIO(file)

    try:
        s3_client.upload_fileobj(file_obj, Bucket= SUPABASE_S3_BUCKET_NAME, Key= storage_key, ExtraArgs= {"ContentType": content_type})
    
        return storage_key
    
    except ClientError as e:
        print("Error while try uploading file")


#GET TEMPORARY IMAGE URL FROM CLOUD SERVICE
def get_img_url(storage_key: str):

    if not storage_key:
        return None
        
    base_url = SUPABASE_S3_ENDPOINT.replace("/s3", "")
    
    public_url = f"{base_url}/object/public/{SUPABASE_S3_BUCKET_NAME}/{storage_key}"
    
    return public_url


#GET IMAGE FROM CLOUD
def get_cloud_image(storage_key: str):

    try:
        response = s3_client.get_object(Bucket= SUPABASE_S3_BUCKET_NAME, Key= storage_key)
        img_byte = response["Body"].read()
        img_stream = io.BytesIO(img_byte)

        img = Image.open(img_stream)
        img.load()

        return img
    
    except ClientError as e:
        print(f"Error {e} occur when try to fetch image from cloud")
        return None