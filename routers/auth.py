from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import field_validator
from pydantic import Field
from pydantic import EmailStr
from pydantic import BaseModel
from fastapi import APIRouter, Request
from jose import JWTError
from fastapi import status
from fastapi import HTTPException
from jose import jwt
from datetime import timezone
from datetime import datetime
from datetime import timedelta
from models import UserRole
from passlib.context import CryptContext
from models import Users
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends
from typing import Annotated
from database import SessionLocal
from sqlalchemy.orm import Session

authRouter = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

BASE_DIR=Path(__file__).resolve().parent.parent
templates=Jinja2Templates(directory=str(BASE_DIR/'templates'))

# pages
@authRouter.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@authRouter.get("/register-page")
def render_register_user(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")
# Routes
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db_dependency = Annotated[Session, Depends(get_db)]
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

SECRET_KEY='JWT_SUPER_SECRET_KEY'
ALGORITHM="HS256"

class Token(BaseModel):
    access_token: str
    token_type: str

class CreateUserRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3)
    first_name: str = Field(min_length=3)
    last_name: str | None = None
    role: UserRole = Field(default=UserRole.USER)
    password: str = Field(min_length=6)
    phone_number: str = Field(min_length=10, max_length=13)

    @field_validator("email", "username")
    @classmethod
    def normalize_credentials(cls, v: str)->str:
        return v.strip().casefold()

    @field_validator("first_name", "last_name")
    @classmethod
    def trim_spaces(cls, v: str)-> str | None:
        return v.strip() if v else v

def authenticate_user(username: str, password: str, db: Session):
    found_user = db.query(Users).filter(Users.username == username.strip().casefold()).first()
    if not found_user:
        return False
    if not bcrypt_context.verify(password, found_user.hashed_password):
        return False
    return found_user

def create_access_token(userId: int, username: str, role: UserRole, expires_delta: timedelta):
    encode = {"sub": username, "id": userId, "role": role}
    expires = datetime.now(timezone.utc)+expires_delta
    encode.update({ "exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: UserRole = payload.get("role")
        if not username or not user_id or not user_role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate the user"
            )
        return {"id": user_id, "role": user_role, "username": username}
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate the user"
        )

@authRouter.post("/create_user", status_code=status.HTTP_201_CREATED)
def create_user(db: db_dependency, create_user_request_form: CreateUserRequest):
    found_user = db.query(Users).filter((Users.email == create_user_request_form.email.strip().casefold()) | (Users.username == create_user_request_form.username.strip().casefold())).first()
    if found_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User email/username already registered with us"
        )
    user_data = create_user_request_form.model_dump(exclude=["password"])
    user_model = Users(**user_data, hashed_password=bcrypt_context.hash(create_user_request_form.password))
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    return {
        "message": "User successfully registered with us",
        "data": {c.name: getattr(user_model, c.name) for c in user_model.__table__.columns if not c.name.startswith("hashed_password")}
    }

@authRouter.post("/token", status_code=status.HTTP_200_OK)
def login_for_access_token(request_form: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    found_user = authenticate_user(request_form.username, request_form.password, db)
    if not found_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate the user"
        )
    access_token = create_access_token(found_user.id, found_user.username, found_user.role, timedelta(minutes=20))
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

