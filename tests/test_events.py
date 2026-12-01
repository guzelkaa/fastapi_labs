"""Тесты эндпоинтов событий (/event/...)"""
import pytest


class TestEventsCRUD:
    """Тестирование CRUD-операций над событиями."""

    def test_get_all_events_empty(self, client):
        response = client.get("/event/")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_all_events_with_data(self, client):
        # Создаём событие
        client.post("/event/new", json={
            "title": "Тестовое событие",
            "image": "test.png",
            "description": "Описание теста",
            "tags": ["test", "api"],
            "location": "Онлайн"
        })

        response = client.get("/event/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Тестовое событие"
        assert "test" in data[0]["tags"]

    def test_get_event_by_id_success(self, client):
        create_resp = client.post("/event/new", json={
            "title": "Событие для получения",
            "image": "img.png",
            "description": "Desc",
            "tags": ["get"],
            "location": "Казань"
        })
        assert create_resp.status_code == 200

        # Получаем список, чтобы взять id
        events = client.get("/event/").json()
        event_id = events[0].get("id") or events[0].get("_id")

        response = client.get(f"/event/{event_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Событие для получения"

    def test_get_event_by_id_not_found(self, client):
        fake_id = "507f1f77bcf86cd799439011"
        response = client.get(f"/event/{fake_id}")
        assert response.status_code == 404
        assert "не найдено" in response.json()["detail"]

    def test_create_event_success(self, client):
        payload = {
            "title": "Новое событие",
            "image": "new.png",
            "description": "Описание",
            "tags": ["new"],
            "location": "Москва"
        }
        response = client.post("/event/new", json=payload)

        assert response.status_code == 200
        assert "успешно создано" in response.json()["message"]
        assert "Новое событие" in response.json()["message"]

    def test_update_event_success(self, client):
        client.post("/event/new", json={
            "title": "Старое название",
            "image": "img.png",
            "description": "Desc",
            "tags": ["upd"],
            "location": "Уфа"
        })
        events = client.get("/event/").json()
        event_id = events[0].get("id") or events[0].get("_id")

        response = client.put(f"/event/{event_id}", json={
            "title": "Обновлённое событие"
        })

        assert response.status_code == 200
        assert response.json()["title"] == "Обновлённое событие"

    def test_update_event_not_found(self, client):
        fake_id = "507f1f77bcf86cd799439011"
        response = client.put(f"/event/{fake_id}", json={"title": "Новое"})
        assert response.status_code == 404

    def test_delete_event_success(self, client):
        client.post("/event/new", json={
            "title": "Для удаления",
            "image": "del.png",
            "description": "Desc",
            "tags": ["del"],
            "location": "Пермь"
        })
        events = client.get("/event/").json()
        event_id = events[0].get("id") or events[0].get("_id")

        response = client.delete(f"/event/{event_id}")
        assert response.status_code == 200
        assert "удалено" in response.json()["message"]

        # Проверяем, что удалено
        check = client.get(f"/event/{event_id}")
        assert check.status_code == 404

    def test_delete_event_not_found(self, client):
        fake_id = "507f1f77bcf86cd799439011"
        response = client.delete(f"/event/{fake_id}")
        assert response.status_code == 404
        assert "не найдено" in response.json()["detail"]


class TestEventsValidation:
    """Тестирование валидации входных данных."""

    def test_create_event_missing_fields(self, client):
        response = client.post("/event/new", json={
            "title": "Только заголовок"
        })
        assert response.status_code == 422

    def test_invalid_object_id(self, client):
        response = client.get("/event/not-a-valid-id")
        assert response.status_code == 422
