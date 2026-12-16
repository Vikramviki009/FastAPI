from models import UserRole, Users
from passlib.context import CryptContext
from fastapi import status
from routers.auth import get_current_user
from test.utils import override_get_db, override_get_current_user, test_user, client, TestingSessionLocal
from routers.users import get_db
from main import app

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client.get("/users/me")
    assert response.status_code == status.HTTP_200_OK
    data=response.json()
    assert data["id"] == 1
    assert data.get("username")=="vikram"
    assert bcrypt_context.verify("Vikram@09", data.get("hashed_password"))

def test_change_password(test_user):
    request_data={
        "current_password": "Vikram@09",
        "new_password": "Vikram@009"
    }
    response = client.patch("/users/change_password", json=request_data)
    assert response.status_code == status.HTTP_200_OK
    db=TestingSessionLocal()
    found_user = db.query(Users).filter(Users.id == 1).first()
    assert bcrypt_context.verify("Vikram@009", found_user.hashed_password)

def test_wrong_current_user_password(test_user):
    request_data={
        "current_password": "Vikram@0009",
        "new_password": "Vikram@009"
    }
    response = client.patch("/users/change_password", json=request_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {
        "detail": "Error on password change"
    }

def test_update_user_phone_number(test_user):
    response = client.patch("/users/update_contact_number", json={
        "phone_number": "7259447741"
    })
    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("message") == "Phone number updated successfully"
    db = TestingSessionLocal()
    found_user = db.query(Users).filter(Users.id == 1).first()
    assert found_user.phone_number == "7259447741"
