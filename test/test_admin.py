# from routers.auth import get_current_user
from routers.auth import get_current_user
from test.utils import override_get_db, override_get_current_user, client, TestingSessionLocal, test_todo
from models import Todos
from fastapi import status
from routers.admin import get_db
from main import app

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user]=override_get_current_user

def test_read_all_authenticated(test_todo):
    response = client.get("/admin/tasks")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{
        "id": 1,
        "title":"Learn to test",
        "description":"Test the code",
        "priority":4,
        "complete":False,
        "owner_id":1
    }]

def test_delete_admin_todo(test_todo):
    response = client.delete("/admin/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    found_todo = db.query(Todos).filter(Todos.id == 1).first()
    assert found_todo is None

def test_delete_admin_not_found(test_todo):
    response = client.delete("/admin/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == { "detail": "Todo with the provided id not found"}