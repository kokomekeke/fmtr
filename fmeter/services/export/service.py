import threading
import time
from uuid import uuid4
from collections import deque

from ..base import FlaskExtension


class ExportJob:
    def __init__(self, parameters: dict):
        self.uuid = str(uuid4())
        self.parameters = parameters

    @property
    def meta(self) -> dict:
        """
        :return: Provides meta information about the export job for the UI
        """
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

        self.queue.append(ExportJob(parameters={
            'test': 'test'
        }))

        self.queue.append(ExportJob(parameters={
            'test': 'test2'
        }))

        self.queue.append(ExportJob(parameters={
            'test': 'test'
        }))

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
            'name':     self.name,
            'slug':     self.slug,
            'enabled':  self.enabled,
            'queue':    [item.meta for item in self.queue]
        }

    def work(self):
        while True:
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.state)
            except BaseException as ex:
                self.logger.error(f"Unable to emit message ({ex}) on SocketIO")

            time.sleep(self.DEFAULT_INTERVAL)
