"""Тесты эндпоинтов пользователей (/user/...)"""
import pytest


class TestUserSignup:
    """Тестирование регистрации пользователя."""

    def test_signup_success(self, client):
        response = client.post("/user/signup", json={
            "email": "kumushbaeva@example.com",
            "password": "StrongPass123!",
            "events": []
        })

        assert response.status_code == 200
        data = response.json()
        assert "успешно зарегистрирован" in data["message"]
        assert "kumushbaeva@example.com" in data["message"]

    def test_signup_conflict(self, client):
        # Сначала создаём пользователя
        client.post("/user/signup", json={
            "email": "kumushbaeva@example.com",
            "password": "StrongPass123!",
            "events": []
        })

        # Повторная регистрация
        response = client.post("/user/signup", json={
            "email": "kumushbaeva@example.com",
            "password": "AnotherPass!",
            "events": []
        })

        assert response.status_code == 409
        assert "уже существует" in response.json()["detail"]

    def test_signup_invalid_email(self, client):
        response = client.post("/user/signup", json={
            "email": "not-an-email",
            "password": "123",
            "events": []
        })
        assert response.status_code == 422  # Validation Error


class TestUserSignin:
    """Тестирование входа пользователя."""

    def test_signin_success(self, client):
        # Регистрируем
        client.post("/user/signup", json={
            "email": "kumushbaeva@example.com",
            "password": "StrongPass123!",
            "events": []
        })

        response = client.post("/user/signin", json={
            "email": "kumushbaeva@example.com",
            "password": "StrongPass123!"
        })

        assert response.status_code == 200
        assert "успешно вошёл" in response.json()["message"]

    def test_signin_user_not_found(self, client):
        response = client.post("/user/signin", json={
            "email": "unknown@example.com",
            "password": "any"
        })

        assert response.status_code == 404
        assert "не найден" in response.json()["detail"]

    def test_signin_wrong_password(self, client):
        client.post("/user/signup", json={
            "email": "kumushbaeva@example.com",
            "password": "StrongPass123!",
            "events": []
        })

        response = client.post("/user/signin", json={
            "email": "kumushbaeva@example.com",
            "password": "WrongPassword!"
        })

        assert response.status_code == 401
        assert "Неверные учётные данные" in response.json()["detail"]
