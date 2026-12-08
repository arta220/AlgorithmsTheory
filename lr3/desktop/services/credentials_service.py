from .db import get_session, Credentials
from exceptions import RecordNotFoundError, InvalidRecordDataError


class CredentialsService:
    @staticmethod
    def get_all():
        session = get_session()
        try:
            return session.query(Credentials).all()
        finally:
            session.close()

    @staticmethod
    def add(website, login, password):
        if not password:
            raise InvalidRecordDataError('пароль обязателен')
        session = get_session()
        try:
            record = Credentials(website=website, login=login, password=password)
            session.add(record)
            session.commit()
            session.refresh(record)
            return record.id
        finally:
            session.close()

    @staticmethod
    def update(record_id, website, login, password):
        if not password:
            raise InvalidRecordDataError('пароль обязателен')
        session = get_session()
        try:
            record = session.get(Credentials, record_id)
            if not record:
                raise RecordNotFoundError(f'запись с id {record_id} не найдена')
            record.website = website
            record.login = login
            record.password = password
            session.commit()
        finally:
            session.close()

    @staticmethod
    def delete(record_id):
        session = get_session()
        try:
            record = session.get(Credentials, record_id)
            if not record:
                raise RecordNotFoundError(f'запись с id {record_id} не найдена')
            session.delete(record)
            session.commit()
        finally:
            session.close()