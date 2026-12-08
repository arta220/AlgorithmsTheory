from datetime import datetime, timezone
from sqlalchemy import func
from .db import get_session, ActivityLog


class ActivityService:
    @staticmethod
    def log(action, record_id=None):
        session = get_session()
        try:
            # время в utc, как у django с use_tz=True
            entry = ActivityLog(
                time=datetime.now(timezone.utc),
                action=action,
                record_id=record_id
            )
            session.add(entry)
            session.commit()
        finally:
            session.close()

    @staticmethod
    def get_logs(limit=50):
        session = get_session()
        try:
            logs = (
                session.query(ActivityLog)
                .order_by(ActivityLog.id.desc())
                .limit(limit)
                .all()
            )
            return list(reversed(logs))
        finally:
            session.close()

    @staticmethod
    def get_statistics():
        # агрегат: количество по каждому действию
        session = get_session()
        try:
            rows = (
                session.query(ActivityLog.action, func.count(ActivityLog.id))
                .group_by(ActivityLog.action)
                .all()
            )
            return dict(rows)
        finally:
            session.close()