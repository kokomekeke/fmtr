import threading
from collections import deque

from .base import FlaskExtension


class AutoExport(FlaskExtension):
    """
    Background service running automated export jobs
    """
    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.queue = deque()

        self.thread = threading.Thread(
            name=f"Thread[{self}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def fetch_export_jobs(self):
        pass

    def work(self):
        pass
