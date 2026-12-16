from fastapi import HTTPException
import pytest
from datetime import timedelta
from models import UserRole
from test.utils import override_get_db, test_user, TestingSessionLocal
from routers.auth import get_db, authenticate_user, create_access_token, SECRET_KEY, ALGORITHM, get_current_user
from main import app
from jose import jwt

app.dependency_overrides[get_db] = override_get_db

def test_authenticate_user(test_user):
    db = TestingSessionLocal()
    response = authenticate_user("Vikram", "Vikram@09", db)
    print({c.name: getattr(response, c.name) for c in response.__table__.columns if not c.name.startswith("_")}, "response")
    assert response.email == "vikramviki09@gmail.com"
    assert response is not None
    non_existant_user = authenticate_user("Vikram09", "Vikrapo", db)
    assert non_existant_user == False

def test_create_access_token(test_user):
    userId=1
    username="Vikram"
    role=UserRole.USER
    dateTimeDelta= timedelta(minutes=5)

    jwtToken = create_access_token(userId, username, role, dateTimeDelta)

    decoded_token = jwt.decode(jwtToken, SECRET_KEY, algorithms=[ALGORITHM], options={
        "verify_signature": False 
    })
    assert decoded_token.get("sub") == username
    assert decoded_token.get("id") == userId
    assert decoded_token.get("role") == role

@pytest.mark.asyncio
async def test_get_current_user_valid_token():
    encode={"sub": "Vikram", "id": 1, "role": UserRole.USER}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    user = await get_current_user(token)

    assert user == {
        "id": 1,
        "role": UserRole.USER,
        "username": "Vikram"
    }

@pytest.mark.asyncio
async def test_get_missing_current_user():
    encode={"id": "Vikram"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token)
    
    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Could not validate the user"