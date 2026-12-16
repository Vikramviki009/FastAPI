from passlib.context import CryptContext
import pytest
from models import Todos, Users, UserRole
from main import app
from fastapi.testclient import TestClient
from database import Base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, StaticPool, text
SQL_ALCHEMY_DATABASE_URL="sqlite:///./testdb.db"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
engine=create_engine(SQL_ALCHEMY_DATABASE_URL, connect_args={
    "check_same_thread": False
}, poolclass=StaticPool)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

client=TestClient(app)

def override_get_db():
    db=TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return { "id": 1, "role": "admin", "username": "Vikram"}

@pytest.fixture
def test_todo():
    todos=Todos(
        title="Learn to test",
        description="Test the code",
        priority=4,
        complete=False,
        owner_id=1
    )
    db=TestingSessionLocal()
    db.add(todos)
    db.commit()
    yield todos
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()

@pytest.fixture
def test_user():
    user_model=Users(
        email="vikramviki09@gmail.com",
        username="vikram",
        first_name="Vikram",
        last_name="Dabali",
        hashed_password=bcrypt_context.hash("Vikram@09"),
        is_active=True,
        role=UserRole.ADMIN,
        phone_number="9342306219"
    )
    db = TestingSessionLocal()
    db.add(user_model)
    db.commit()
    yield user_model
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()
