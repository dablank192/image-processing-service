from atexit import register

from fastapi import APIRouter, Depends
from app.schemas import schema
from app.repo.user_repo import User
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated


router = APIRouter(prefix= "/api/v1", tags= ["User"])


@router.post("/login", response_model= schema.Token)
def user_login(data: Annotated[OAuth2PasswordRequestForm, Depends()], user: User = Depends()):
    login = user.user_login(data= data)

    return login


@router.post("/register", response_model= schema.UserOut)
def create_user(data: schema.UserBase, user: User = Depends()):
    register = user.create_user(data= data)

    return register