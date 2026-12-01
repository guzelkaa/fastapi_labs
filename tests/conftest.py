"""
Тесты для API планировщика (ПЗ №11 — тестирование комплекса компонентов API)
Кумушбаева Г.А., ИВТ-ПО-401б

Запуск:
    cd planner
    pip install -r requirements.txt
    pytest tests/ -v

Используется mongomock-motor (in-memory MongoDB), реальный MongoDB не требуется.
"""
import sys
from pathlib import Path

# Добавляем корень проекта в sys.path, чтобы импорты models/main работали
ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest
import mongomock
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
from beanie import init_beanie
from unittest.mock import patch

from models.events import Event
from models.users import User


# Патч для совместимости mongomock с новыми версиями Motor/Beanie
_original_list_collection_names = mongomock.Database.list_collection_names

def _patched_list_collection_names(self, filter=None, session=None, **kwargs):
    return _original_list_collection_names(self, filter=filter, session=session)

mongomock.Database.list_collection_names = _patched_list_collection_names


@pytest.fixture(autouse=True)
def setup_test_db():
    """Инициализация in-memory MongoDB и подмена initialize_database приложения."""
    import asyncio

    async def _init():
        client = AsyncMongoMockClient()
        db = client.get_database("test_planner")
        await init_beanie(database=db, document_models=[Event, User])
        return db

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    db = loop.run_until_complete(_init())

    async def fake_initialize():
        await init_beanie(database=db, document_models=[Event, User])

    with patch("database.connection.initialize_database", new=fake_initialize):
        yield

    # Очистка после теста
    loop.run_until_complete(Event.find_all().delete())
    loop.run_until_complete(User.find_all().delete())
    loop.close()


@pytest.fixture
def client():
    """Клиент для тестирования приложения без запуска сервера."""
    from main import app
    with TestClient(app) as c:
        yield c