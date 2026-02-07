from fastapi import APIRouter, Depends, HTTPException, Path
from typing import Annotated
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from models import Users  # Import the Users model
from database import SessionLocal
from starlette import status
from routers.auth import get_current_user
from passlib.context  import CryptContext


router = APIRouter(
    prefix="/user",
    tags=["user"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)] 
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserVerfication(BaseModel):
    password: str
    new_password: str = Field(min_length=6)

@router.get("/", status_code=status.HTTP_200_OK)
async def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user_model

@router.put("/password", status_code=status.HTTP_204_NO_CONTENT)
async def update_password(user: user_dependency, db: db_dependency, verification: UserVerfication):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication failed")
    user_mode = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_mode is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not bcrypt_context.verify(verification.password, user_mode.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
    user_mode.hashed_password = bcrypt_context.hash(verification.new_password)
    db.add(user_mode)
    db.commit()
    