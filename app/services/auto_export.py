import threading
from collections import deque

from .base import FlaskService


class AutoExportService(FlaskService):
    """
    Background service running automated export jobs
    """
    def __init__(self, app=None):
        FlaskService.__init__(self, app=app)

        self.queue = deque()

        self.thread = threading.Thread(
            name=f"Thread[{self}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return '<AutoExportService>'

    def fetch_export_jobs(self):
        pass

    def work(self):
        pass
