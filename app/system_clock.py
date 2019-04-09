import time
from threading import Thread
from datetime import datetime


class SystemClock:
    def __init__(self, app=None):
        self.app = None
        self.thread = None

        self.refresh_interval = 1
        self.start_thread()

        if app:
            self.init_app(app)

    def init_app(self, app):
        app.system_clock = self  # Attach is_working instance to current_app context
        self.app = app  # App proxy to be used inside this class

        self.start_thread()

    def __str__(self):
        return "<SystemClock>"

    @property
    def utc(self) -> dict:
        return dict(date=datetime.now().strftime("%Y-%m-%d"),
                    time=datetime.now().strftime("%H:%M:%S"))

    def start_thread(self):
        self.thread = Thread(target=self.worker,
                             name="FMeter - SystemClock thread",
                             daemon=True)
        self.thread.start()

    def worker(self):
        """
        Worker function runs the SystemClock loop
        :return:
        """
        import app
        while True:
            """
            Pushing SystemClock to Frontend over websocket.
            """
            try:
                app.kernel().socketio.emit('system_clock', self.utc)
            except BaseException as ex:
                self.app.logger.error('Sending system_clock failed... %s' % str(ex))

            time.sleep(self.refresh_interval)
