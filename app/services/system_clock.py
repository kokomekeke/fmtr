import time
import threading
from datetime import datetime

from .base import FlaskService


class SystemClockService(FlaskService):
    DEFAULT_INTERVAL = 1
    SOCKETIO_CHANNEL = 'system_clock'

    def __init__(self, app=None):
        FlaskService.__init__(self, app=app)

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[{ str(self) }]",
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return "<SystemClockService>"

    @property
    def interval(self) -> int:
        return self.app.config.get('FMETER_SYSTEM_CLOCK_REFRESH_INTERVAL') or self.DEFAULT_INTERVAL

    @property
    def date(self) -> str:
        return datetime.now().strftime("%Y-%m-%d")

    @property
    def time(self) -> str:
        return datetime.now().strftime("%H:%M:%S")

    def work(self):
        """
        Worker function runs the SystemClock loop
        """
        while True:
            """
            Pushing SystemClock to Frontend over SocketIO.
            """
            try:
                self.app.extensions['socketio'].emit(self.SOCKETIO_CHANNEL, dict(
                    date=self.date,
                    time=self.time
                ))
            except BaseException as ex:
                self.logger.error('Sending system_clock failed... %s' % str(ex))

            time.sleep(self.interval)
