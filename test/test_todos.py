from routers.auth import get_current_user
from routers.todos import get_db
from main import app
from test.utils import client, TestingSessionLocal, test_todo, override_get_db, override_get_current_user
from fastapi import status
from models import Todos

app.dependency_overrides[get_db]= override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_get_all_authenticated(test_todo):
    response = client.get("/todos")
    assert response.status_code== status.HTTP_200_OK
    assert response.json() == [{
        "id": 1,
        "title":"Learn to test",
        "description":"Test the code",
        "priority":4,
        "complete":False,
        "owner_id":1
    }]

def test_read_one_authenticated(test_todo):
    response = client.get("/todos/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": 1,
        "title":"Learn to test",
        "description":"Test the code",
        "priority":4,
        "complete":False,
        "owner_id":1
    }

def test_read_one_not_found(test_todo):
    response = client.get("/todos/999")
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json() == { "detail": "A Todo item with the provided id not found"}

def test_create_todo(test_todo):
    request_data={
        "title": "testing two",
        "description": "Learning two",
        "priority": 2,
        "complete": False
    }

    response = client.post("/todos", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 2).first()
    assert model.title == request_data.get("title")

def test_patch_todo(test_todo):
    request_data={
        "title": "testing patch",
        "priority": 1
    }

    response = client.patch("/todos/1", json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id":1,
        "title": "testing patch",
        "priority": 1,
        "description": "Test the code",
        "complete": False,
        "owner_id": 1
    }

def test_not_found_patch_todo(test_todo):
    request_data={
        "title": "testing patch",
        "priority": 1
    }

    response = client.patch("/todos/999", json=request_data)
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json()=={
        "detail": "Todos with the provided id and user id not found"
    }

def test_delte_todo(test_todo):
    response = client.delete("/todos/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db=TestingSessionLocal()
    found_todo = db.query(Todos).filter(Todos.id == 1).first()
    assert not found_todo