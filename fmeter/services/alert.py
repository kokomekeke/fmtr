import threading

from time import sleep
from .base import FlaskExtension


class Alert(FlaskExtension):
    """
    Service for pushing notifications to operators based on filtered events.
    """
    INTERVAL = 10

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.thread = threading.Thread(
            name=f"Thread[<{self.__class__.__name__}>]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def work(self):
        while True:
            if self.enabled:
                pass

            sleep(self.INTERVAL)
