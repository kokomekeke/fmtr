import time
import threading
from datetime import datetime

from .base import FlaskExtension


class SystemClock(FlaskExtension):
    DEFAULT_INTERVAL = 30
    SOCKETIO_CHANNEL = 'system_clock'

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[<{self.__class__.__name__}>]",
            daemon=True
        )
        self.thread.start()

    @property
    def interval(self) -> int:
        return self.app.config.get('FMETER_SYSTEM_CLOCK_REFRESH_INTERVAL') or self.DEFAULT_INTERVAL

    @property
    def datetime_now(self) -> datetime:
        return datetime.now()

    @property
    def date(self) -> str:
        return self.datetime_now.strftime("%Y-%m-%d")

    @property
    def time(self) -> str:
        return self.datetime_now.strftime("%H:%M:%S")

    @property
    def timestamp(self) -> float:
        return self.datetime_now.timestamp() * 1e3



    @property
    def state(self) -> dict:
        return {
            'enabled':   self.enabled,
            'date':      self.date,
            'time':      self.time,
            'timestamp': self.timestamp
        }

    def work(self):
        """
        Pushing SystemClock to Frontend over SocketIO.
        """
        while True:
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.timestamp)
            except BaseException as ex:
                self.logger.error('Emitting system_clock failed... %s' % str(ex))

            time.sleep(self.interval)
