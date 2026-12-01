"""Тесты корневого эндпоинта и общих компонентов."""
import pytest


def test_home_page(client):
    """Главная страница должна отдавать HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    # Проверяем наличие ключевых элементов шаблона
    assert "Гузель" in response.text or "Добро пожаловать" in response.text or "событий" in response.text.lower()


def test_openapi_docs_available(client):
    """Проверка доступности автоматической документации OpenAPI."""
    response = client.get("/docs")
    assert response.status_code == 200

    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data["info"]["title"] == "Планировщик Кумушбаевой"
    paths = data.get("paths", {})
    assert any("/user/signup" in p or p.endswith("/signup") for p in paths)
    assert any("event" in p for p in paths)
