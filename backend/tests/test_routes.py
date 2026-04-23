import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app("testing")
    with app.test_client() as client:
        yield client


def test_missing_file(client):
    response = client.post("/api/optimize")
    assert response.status_code == 400
    assert response.json["code"] == "MISSING_FILE"


def test_invalid_extension(client):
    data = {"file": (b"fakecontent", "image.gif")}
    response = client.post("/api/optimize", data=data, content_type="multipart/form-data")
    assert response.status_code == 415
    assert response.json["code"] == "INVALID_FILE_TYPE"

