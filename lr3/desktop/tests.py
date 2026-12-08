import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch, MagicMock

# импортируем модели и сервисы десктопа
from services.db import Base, Credentials, ActivityLog, get_session
from services.credentials_service import CredentialsService
from services.activity_service import ActivityService
from exceptions import RecordNotFoundError, InvalidRecordDataError


# фикстура для создания движка sqlite в памяти
@pytest.fixture(scope="module")
def test_engine():
    return create_engine("sqlite:///:memory:")


# создание таблиц перед тестом и удаление после него
@pytest.fixture(autouse=True)
def setup_test_db(test_engine):
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)


# предоставление сессии sqlalchemy для тестов
@pytest.fixture
def db_session(test_engine, setup_test_db):
    Session = sessionmaker(bind=test_engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()


# подмена get_session на тестовую сессию во всех сервисах
@pytest.fixture(autouse=True)
def mock_get_session(db_session):
    with patch('services.db.get_session', return_value=db_session):
        yield


class TestCredentialsService:

    # проверка добавления корректной записи
    def test_add_valid_record(self):
        record_id = CredentialsService.add("https://test.com", "user1", "pass123")
        assert record_id is not None

        records = CredentialsService.get_all()
        assert len(records) == 1
        assert records[0].website == "https://test.com"
        assert records[0].login == "user1"
        assert records[0].password == "pass123"

    # проверка выброса исключения при пустом пароле
    def test_add_empty_password_raises_error(self):
        with pytest.raises(InvalidRecordDataError, match="пароль обязателен"):
            CredentialsService.add("https://test.com", "user1", "")

    # проверка обновления существующей записи
    def test_update_existing_record(self):
        rid = CredentialsService.add("https://old.com", "old_user", "old_pass")
        CredentialsService.update(rid, "https://new.com", "new_user", "new_pass")

        records = CredentialsService.get_all()
        assert len(records) == 1
        assert records[0].website == "https://new.com"
        assert records[0].password == "new_pass"

    # проверка выброса исключения при обновлении несуществующей записи
    def test_update_nonexistent_record_raises_error(self):
        with pytest.raises(RecordNotFoundError, match="не найдена"):
            CredentialsService.update(9999, "x", "y", "z")

    # проверка удаления существующей записи
    def test_delete_existing_record(self):
        rid = CredentialsService.add("https://del.com", "d", "dp")
        CredentialsService.delete(rid)
        assert len(CredentialsService.get_all()) == 0

    # проверка выброса исключения при удалении несуществующей записи
    def test_delete_nonexistent_record_raises_error(self):
        with pytest.raises(RecordNotFoundError, match="не найдена"):
            CredentialsService.delete(9999)

    # проверка возврата пустого списка при отсутствии записей
    def test_get_all_returns_empty_list_when_no_records(self):
        assert CredentialsService.get_all() == []


class TestActivityService:

    # проверка создания записи лога при действии
    def test_log_action_creates_entry(self):
        ActivityService.log("ADD", 1)
        logs = ActivityService.get_logs()

        assert len(logs) == 1
        assert logs[0].action == "ADD"
        assert logs[0].record_id == 1

    # проверка корректного агрегирования статистики по действиям
    def test_statistics_aggregates_correctly(self):
        ActivityService.log("ADD", 1)
        ActivityService.log("ADD", 2)
        ActivityService.log("DELETE", 1)

        stats = ActivityService.get_statistics()
        assert stats["ADD"] == 2
        assert stats["DELETE"] == 1

    # проверка ограничения количества возвращаемых логов (50 шт.)
    def test_get_logs_respects_limit_of_50(self):
        for i in range(60):
            ActivityService.log("ADD", i)

        logs = ActivityService.get_logs()
        assert len(logs) == 50
        # последние добавленные должны быть в конце списка
        assert logs[-1].record_id == 59

    # проверка возврата пустой статистики при отсутствии логов
    def test_statistics_empty_when_no_logs(self):
        assert ActivityService.get_statistics() == {}

    # проверка логирования действия без привязки к записи (record_id=None)
    def test_log_with_none_record_id(self):
        ActivityService.log("LOGIN", None)
        logs = ActivityService.get_logs()
        assert logs[0].action == "LOGIN"
        assert logs[0].record_id is None