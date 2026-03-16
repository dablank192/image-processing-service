from sqlmodel import SQLModel, create_engine
from app.core.config import settings


DATABASE_NAME = settings.database_name
DATABASE_PORT = settings.database_port
DATABASE_USERNAME = settings.database_username
DATABASE_PASSWORD = settings.database_password
DATABASE_HOST = settings.database_host


postgres_url = f"postgresql://{DATABASE_USERNAME}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"

engine = create_engine(postgres_url)

def create_db_and_table():
    SQLModel.metadata.create_all(engine)
