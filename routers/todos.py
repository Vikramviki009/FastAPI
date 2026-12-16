import traceback
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from routers.auth import get_current_user
from fastapi import HTTPException, Request
from fastapi import Path
from pathlib import Path as pathLibPath
from fastapi import status
from models import Todos
from fastapi import Depends
from typing import Annotated
from typing import Optional
from pydantic import Field
from pydantic import BaseModel
from database import SessionLocal
from sqlalchemy.orm import Session
from fastapi.routing import APIRouter

todosRouter = APIRouter(
    prefix="/todos",
    tags=["Todos"]
)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

BASE_DIR=pathLibPath(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR/'templates'))

class TodoRequest(BaseModel):
    title:str=Field(min_length=3)
    description: str=Field(min_length=3, max_length=100)
    priority: int=Field(ge=1, le=7)
    complete: bool

    model_config= {
        "json_schema_extra":{
            "example":{
                "title": "test title",
                "description": "test description",
                "priority": 3,
                "complete": False
            }
        }
    }

class TodoPatchRequest(BaseModel):
    title: Optional[str] = Field(min_length=3, default=None)
    description: Optional[str] = Field(min_length=3, max_length=100, default=None)
    priority: Optional[int] = Field(ge=1, le=7, default=None)
    complete: Optional[bool] = None

db_dependency= Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


def redirect_to_login():
    redirect_response = RedirectResponse(url='/auth/login-page', status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key="access_token")
    return redirect_response

# Pages
@todosRouter.get("/todo-page")
async def render_todos_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        # print(user, "user")
        if user is None:
            return redirect_to_login()
        todos= db.query(Todos).filter(Todos.owner_id == user.get("id")).all()
        return templates.TemplateResponse(request=request, name="todos.html", context={
            "todos": todos,
            "user": user
        })
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        return redirect_to_login()

@todosRouter.get("/add-todo-page")
async def add_todo_page(request: Request):
    try:
        user = await get_current_user(request.cookies.get("access_token"));
        if user is None:
            return redirect_to_login()
        return templates.TemplateResponse(request=request, name="add-todo.html", context={
            "user": user
        })
    except Exception as e:
        print(e)
        traceback.print_exc()
        return redirect_to_login()

@todosRouter.get("/edit-todo-page/{todo_id}")
async def edit_todo(request: Request, db: db_dependency, todo_id: int = Path(gt=0, description="Value should be greater than zero")):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()
        todo= db.query(Todos).filter(Todos.id == todo_id, Todos.owner_id == user.get("id")).first()
        if todo is None:
            return RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)
        return templates.TemplateResponse(request=request, name='edit-todo.html', context={
            "user": user,
            "todo": todo
        })
    except Exception as e:
        print(e)
        traceback.print_exc()
        return redirect_to_login()



# Endpoints
@todosRouter.get("/")
async def read_all(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()

@todosRouter.get("/{todo_id}", status_code=status.HTTP_200_OK)
async def read_one_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0, description="Value should be greater than zero")):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    todo_model = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if todo_model is not None:
        return todo_model
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="A Todo item with the provided id not found"
    )

@todosRouter.post("/", status_code=status.HTTP_201_CREATED)
async def add_todo(user: user_dependency, db:db_dependency, todo_request:TodoRequest):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    data_model = Todos(**todo_request.model_dump(), owner_id=user.get("id"))
    db.add(data_model)
    db.commit()

@todosRouter.patch("/{todo_id}", status_code=status.HTTP_200_OK)
async def update_todos(user: user_dependency, todo_patch_request: TodoPatchRequest, db: db_dependency, todo_id: int = Path(ge=1)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    found_todo = db.query(Todos).filter(todo_id == Todos.id, Todos.owner_id == user.get("id")).first()
    if found_todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todos with the provided id and user id not found"
        )
    todo_to_update = todo_patch_request.model_dump(exclude_unset=True)
    for key, value in todo_to_update.items():
        setattr(found_todo, key, value)
    db.commit()
    db.refresh(found_todo)
    return found_todo

@todosRouter.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user: user_dependency,db: db_dependency, todo_id: int = Path(ge=1, description="Path id is required for deleting")):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication Failed"
        )
    todo_model = db.query(Todos).filter(Todos.id == todo_id, Todos.owner_id == user.get("id")).first()
    if todo_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo with the provided id not found"
        )
    db.delete(todo_model)
    db.commit()
