from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_name: str
    database_host: str
    database_username: str
    database_password: str
    database_port: int
    secret_key: str
    algorithms: str
    access_token_expire_minutes: int
    supabase_s3_endpoint: str
    supabase_s3_access_key: str
    supabase_s3_secret_key: str
    supabase_s3_region: str
    supabase_s3_bucket_name: str
    broker_url: str

    class Config:
        env_file = ".env"

settings = Settings()