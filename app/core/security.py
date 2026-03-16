from typing import Annotated
import jwt
from datetime import datetime, timedelta
from app.schemas.schema import TokenData
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.db.session import SessionDep
from app.models import model
from sqlmodel import select
from app.core.config import settings


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")
SECRET_KEY = settings.secret_key

ALGORITHMS = settings.algorithms

ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes


def create_access_token(data: dict, expire_time: timedelta | None):
    to_encode = data.copy()

    if expire_time:
        expire = datetime.now() + expire_time
    else:
        expire = datetime.now() + timedelta(minutes=60)

    to_encode.update({"exp": expire})
    token_encoded = jwt.encode(to_encode, SECRET_KEY, ALGORITHMS)

    return token_encoded


def verify_access_token(token: str, credential_exception):
    decoded_token = jwt.decode(token, SECRET_KEY, ALGORITHMS)
    user_id : int = decoded_token.get("user_id")

    try:
        if not user_id:
            raise credential_exception
        
        token_data = TokenData(id= user_id)

    except InvalidTokenError as e:
        raise credential_exception
    
    return token_data


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: SessionDep):
    credential_exception = HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail= "Can't validate user", headers= {"WWW-Authenticate": "Bearer"})

    user_token = verify_access_token(token, credential_exception)

    query = select(model.User).where(model.User.id == user_token.id)
    user = db.exec(query).first()

    if not user:
        raise credential_exception
    
    return user