import threading

from time import sleep
from .base import FlaskService


class AlertService(FlaskService):
    """
    Service for pushing notifications to operators based on filtered events.
    """
    INTERVAL = 10

    def __init__(self, app=None):
        FlaskService.__init__(self, app=app)

        self.thread = threading.Thread(
            name=f"Thread[{self}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return '<AlertService>'

    def work(self):
        while True:
            # self.fetch_backup_jobs()
            if self.enabled:
                # self.process_job()
                pass

            sleep(self.INTERVAL)
