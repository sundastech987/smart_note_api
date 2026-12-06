
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db import get_session


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)


def override_get_session():
    with Session(test_engine) as session:
        yield session


app.dependency_overrides[get_session] = override_get_session

SQLModel.metadata.create_all(test_engine)

client = TestClient(app)


def create_test_user():
    unique_id = uuid4().hex[:8]
    username = f"pytestuser_{unique_id}"
    password = "TestPass@123"

    response = client.post(
        "/users/register",
        json={
            "username": username,
            "email": f"pytest_{unique_id}@example.com",
            "password": password
        }
    )

    assert response.status_code == 201

    return username, password


def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Smart Notes API"
    }


def test_invalid_route():
    response = client.get("/invalid-route")

    assert response.status_code == 404


def test_user_registration():
    username, password = create_test_user()

    response = client.post(
        "/users/login",
        data={"username": username, "password": password}
    )

    assert response.status_code == 200


def test_user_login():
    username, password = create_test_user()

    response = client.post(
        "/users/login",
        data={"username": username, "password": password}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_invalid_login():
    username, password = create_test_user()

    response = client.post(
        "/users/login",
        data={
            "username": username,
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_get_notes_without_login():
    response = client.get("/notes/")

    assert response.status_code == 401


def test_create_note():
    username, password = create_test_user()

    login_response = client.post(
        "/users/login",
        data={"username": username, "password": password}
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/notes/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Pytest Note",
            "content": "This note was created using automated testing."
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Pytest Note"


def test_user_cannot_access_another_users_note():
    username1, password1 = create_test_user()
    username2, password2 = create_test_user()

    login1 = client.post(
        "/users/login",
        data={"username": username1, "password": password1}
    )

    token1 = login1.json()["access_token"]

    note_response = client.post(
        "/notes/",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "title": "Private Note",
            "content": "This note belongs to user one."
        }
    )

    note_id = note_response.json()["id"]

    login2 = client.post(
        "/users/login",
        data={"username": username2, "password": password2}
    )

    token2 = login2.json()["access_token"]

    response = client.get(
        f"/notes/{note_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_update_note():
    username, password = create_test_user()

    login_response = client.post(
        "/users/login",
        data={"username": username, "password": password}
    )

    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    note_response = client.post(
        "/notes/",
        headers=headers,
        json={
            "title": "Original Title",
            "content": "Original content."
        }
    )

    note_id = note_response.json()["id"]

    response = client.put(
        f"/notes/{note_id}",
        headers=headers,
        json={
            "title": "Updated Title",
            "content": "Updated content."
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["content"] == "Updated content."


def test_delete_note():
    username, password = create_test_user()

    login_response = client.post(
        "/users/login",
        data={"username": username, "password": password}
    )

    token = login_response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    note_response = client.post(
        "/notes/",
        headers=headers,
        json={
            "title": "Note to Delete",
            "content": "This note will be deleted."
        }
    )

    note_id = note_response.json()["id"]

    response = client.delete(
        f"/notes/{note_id}",
        headers=headers
    )

    assert response.status_code == 204

    check_response = client.get(
        f"/notes/{note_id}",
        headers=headers
    )

    assert check_response.status_code == 404



@app.get("/healthz")
def health_check():
    return {"status": "healthy"}


def test_health_check():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

