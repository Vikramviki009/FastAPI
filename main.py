from fastapi.responses import RedirectResponse
from unicodedata import name
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi import status
from routers import users, auth, todos, admin
from database import engine
import models
from fastapi import FastAPI

app = FastAPI()

models.Base.metadata.create_all(bind=engine)
BASE_DIR=Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR/'static')), name='static')
@app.get("/")
def test():
    return RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)

@app.get("/healthy", status_code=status.HTTP_200_OK)
def health_check():
    return {
        "status": "Healthy"
    }

app.include_router(auth.authRouter)
app.include_router(todos.todosRouter)
app.include_router(admin.admin_router)
app.include_router(users.user_router)
