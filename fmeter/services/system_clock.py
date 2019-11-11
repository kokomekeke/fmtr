import time
import threading
from datetime import datetime

from .base import FlaskExtension


class SystemClock(FlaskExtension):
    DEFAULT_INTERVAL = 1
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
    def date(self) -> str:
        return datetime.now().strftime("%Y-%m-%d")

    @property
    def time(self) -> str:
        return datetime.now().strftime("%H:%M:%S")

    @property
    def state(self) -> dict:
        return {
            'enabled': self.enabled,
            'date': self.date,
            'time': self.time
        }

    def work(self):
        """
        Pushing SystemClock to Frontend over SocketIO.
        """
        while True:
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, {
                        'date': self.date,
                        'time': self.time
                })
            except BaseException as ex:
                self.logger.error('Emitting system_clock failed... %s' % str(ex))

            time.sleep(self.interval)
