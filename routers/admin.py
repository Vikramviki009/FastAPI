from fastapi import Path
from models import Todos
from fastapi import HTTPException
from models import UserRole
from fastapi import status
from routers.auth import get_current_user
from fastapi import Depends
from typing import Annotated
from database import SessionLocal
from fastapi import APIRouter
from sqlalchemy.orm import Session
admin_router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@admin_router.get("/tasks", status_code=status.HTTP_200_OK)
def get_all_tasks(user: user_dependency, db: db_dependency):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    if not user.get("role") == UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Authorization Failed"
        )
    return db.query(Todos).all()

@admin_router.delete("/{deleteId}", status_code=status.HTTP_204_NO_CONTENT)
def admin_todo_delete(user: user_dependency, db: db_dependency, deleteId: int = Path(gt=0)):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    if not user.get("role") == UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Authorization Failed"
        )

    found_todo_model = db.query(Todos).filter(Todos.id == deleteId).first()
    if found_todo_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo with the provided id not found"
        )
    db.delete(found_todo_model)
    db.commit()