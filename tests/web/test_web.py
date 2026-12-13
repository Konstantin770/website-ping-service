from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_stylesheet():
    response = client.get("/static/style.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]
    assert ".up" in response.text
    assert ".down" in response.text
    assert ".unknown" in response.text


def test_javascript():
    response = client.get("/static/script.js")

    assert response.status_code == 200
    assert "/api/sites" in response.text
    assert "setInterval" in response.text
