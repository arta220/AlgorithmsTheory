from django.db.models import Count
from .models import ActivityLog

class ActivityLogger:
    def log(self, action, record_id):
        ActivityLog.objects.create(action=action, record_id=record_id)

    def get_logs(self):
        logs = list(ActivityLog.objects.order_by('-id')[:50])
        return [
            {'time': l.time, 'action': l.action, 'record_id': l.record_id}
            for l in reversed(logs)
        ]

    def get_statistics(self):
        rows = ActivityLog.objects.values('action').annotate(count=Count('id'))
        return {r['action']: r['count'] for r in rows}

activity_logger = ActivityLogger()