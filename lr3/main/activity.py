from datetime import datetime
from collections import defaultdict


class ActivityLogger:
    def __init__(self):
        self.logs = []
        self.statistics = defaultdict(int)

    def log(self, action, record_id):
        self.logs.append({
            'time': datetime.now(),
            'action': action,
            'record_id': record_id
        })

        self.statistics[action] += 1

    def get_logs(self):
        return list(reversed(self.logs[-50:]))

    def get_statistics(self):
        return dict(self.statistics)


activity_logger = ActivityLogger()
