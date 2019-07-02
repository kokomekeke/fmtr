import os
import datetime
import threading
import platform
import datetime
import time
import psutil


from .base import FlaskExtension


class ResourceMonitoring(FlaskExtension):
    DEFAULT_INTERVAL = 15  # seconds
    SOCKETIO_CHANNEL = 'resource_monitoring'

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[{ self }]",
            daemon=True
        )
        self.thread.start()

    @property
    def interval(self) -> int:
        return self.DEFAULT_INTERVAL

    @property
    def instruments(self) -> list:
        raise NotImplementedError

    @property
    def devices(self) -> list:
        raise NotImplementedError

    @property
    def info(self) -> dict:
        return dict(
            instruments=self.instruments,
            devices=self.devices,
        )

    def work(self):
        while True:
            """
            Pushing Workstation state to Frontend over SocketIO.
            """
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.info)
            except BaseException as ex:
                self.logger.error(f"Unable to emit message ({ex}) on SocketIO")

            time.sleep(self.interval)
