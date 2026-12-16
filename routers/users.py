from pydantic import BaseModel
from pydantic import Field
from passlib.context import CryptContext
from models import Users
from fastapi import HTTPException
from fastapi import Path
from fastapi import status
from routers.auth import get_current_user
from fastapi import Depends
from typing import Annotated
from database import SessionLocal
from fastapi import APIRouter
from sqlalchemy.orm import Session

bcrypt_context=CryptContext(schemes=["bcrypt"], deprecated="auto")

user_router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

class PasswordPayload(BaseModel):
    current_password: str
    new_password: str = Field(min_length=6)

class PhoneNumberPayload(BaseModel):
    phone_number: str = Field(min_length=10, max_length=13)

@user_router.get("/me", status_code=status.HTTP_200_OK)
def get_user_info(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    # print(user_model, "user model")
    return user_model

@user_router.patch("/change_password", status_code=status.HTTP_200_OK)
def change_user_password(user: user_dependency, db: db_dependency, passwordPayload: PasswordPayload):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if not bcrypt_context.verify(passwordPayload.current_password, user_model.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error on password change"
        )
    user_model.hashed_password = bcrypt_context.hash(passwordPayload.new_password)
    db.commit()
    return {
        "message": "Password updated successfully"
    }

@user_router.patch("/update_contact_number", status_code=status.HTTP_200_OK)
def update_phone_number(user: user_dependency, db: db_dependency, phone_payload: PhoneNumberPayload):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate the User"
        )
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if not user_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    user_model.phone_number = phone_payload.phone_number
    db.commit()
    db.refresh(user_model)
    return {
        "message": "Phone number updated successfully",
        "data": {c.name: getattr(user_model, c.name) for c in user_model.__table__.columns if not c.name.startswith("hashed_password")}
    }
