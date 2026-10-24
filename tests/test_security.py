import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fastapi"))

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def get_token(username, password):
    response = client.post("/auth/token", data={"username": username, "password": password})
    return response.json()["access_token"]


def test_no_token():
    response = client.get("/predictions/1")
    assert response.status_code == 401


def test_other_user_prediction():
    # prediction 3 e do usuario "cliente"
    token = get_token("admin", "admin")
    response = client.get("/predictions/3", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


def test_extra_field():
    token = get_token("cliente", "cliente123")
    response = client.post(
        "/predict",
        json={"text": "My order never arrived.", "is_admin": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422
