import threading
import time
from uuid import uuid4
from collections import deque

from ..base import FlaskExtension


class ExportJob:
    def __init__(self, parameters: dict):
        self.uuid = uuid4()
        self.parameters = parameters

    def meta(self) -> dict:
        return {
            'id':         self.uuid,
            'parameters': self.parameters
        }

    def execute(self):
        raise NotImplementedError


class Export(FlaskExtension):
    DEFAULT_INTERVAL = 15  # seconds
    SOCKETIO_CHANNEL = 'export'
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

    @property
    def state(self) -> dict:
        return {
            'name': self.name,
            'enabled': self.enabled,
            'queue': list(self.queue)
        }

    def work(self):
        while True:
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.state)
            except BaseException as ex:
                self.logger.error(f"Unable to emit message ({ex}) on SocketIO")

            time.sleep(self.DEFAULT_INTERVAL)
