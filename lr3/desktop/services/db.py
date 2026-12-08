import os
import time
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from exceptions import DatabaseUnavailableError


Base = declarative_base()


class Credentials(Base):
    # таблица должна совпадать с django-моделью main_credentials
    __tablename__ = 'main_credentials'
    id = Column(Integer, primary_key=True)
    website = Column(String(200), default='')
    login = Column(String(20), default='')
    password = Column(String(20))


class ActivityLog(Base):
    # таблица должна совпадать с django-моделью main_activitylog
    __tablename__ = 'main_activitylog'
    id = Column(Integer, primary_key=True)
    time = Column(DateTime(timezone=True))
    action = Column(String(20))
    record_id = Column(Integer, nullable=True)


def get_url():
    user = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', 'postgres')
    host = os.getenv('DB_HOST', '127.0.0.1')
    port = os.getenv('DB_PORT', '5432')
    name = os.getenv('DB_NAME', 'password_manager')
    return f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}'


_engine = None
_session_factory = None


def get_engine():
    # один engine на всё приложение
    global _engine, _session_factory
    if _engine is None:
        _engine = create_engine(get_url(), pool_pre_ping=True)
        _session_factory = sessionmaker(bind=_engine)
    return _engine


def get_session():
    get_engine()
    return _session_factory()


def wait_for_db(timeout=60, delay=2):
    # ждём, пока бд поднимется и django применит миграции
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            session = get_session()
            session.query(Credentials).first()
            session.close()
            return
        except Exception:
            time.sleep(delay)
    raise DatabaseUnavailableError('база данных недоступна')