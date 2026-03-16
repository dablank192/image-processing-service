from app.models import model
from app.schemas import schema
from app.db.session import SessionDep
from app.core.security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.utils.helpers import verify_hashed_password, get_hashed_password, generate_username
from sqlmodel import select
from fastapi import HTTPException, status
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm


class User:

    def __init__(self, db: SessionDep):
        self.db = db

    def create_user(self, data: schema.UserBase):
        password = get_hashed_password(data.password)
        new_user = model.User(email= data.email, password= password)

        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)

        return new_user
    
    def user_login(self, data: OAuth2PasswordRequestForm):
        check_user = select(model.User).where(model.User.email == data.username)
        user = self.db.exec(check_user).first()
        
        if not user:
            raise HTTPException(status_code= status.HTTP_403_FORBIDDEN, detail= "Invalid Credentials")
        

        password = verify_hashed_password(data.password, user.password)

        if not password:
            raise HTTPException(status_code= status.HTTP_403_FORBIDDEN, detail= "Invalid Credentials")
        
        token_time = timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)
        user_token = create_access_token(data= {"user_id": user.id}, expire_time= token_time)

        return schema.Token(access_token= user_token, token_bearer= "bearer")
