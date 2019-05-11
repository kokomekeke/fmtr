import time
from threading import Thread
from datetime import datetime


class SystemClock:
    app = None
    thread = None
    refresh_interval = 0

    def __init__(self, app=None):
        if app:
            self.init_app(app)

    def init_app(self, app):
        if not hasattr(app, 'extensions'):
            app.extensions = {}

        app.extensions['system_clock'] = self
        app.system_clock = self  # Attach is_working instance to current_app context
        self.app = app  # App proxy to be used inside this class

        self.refresh_interval = app.config.get('FMETER_SYSTEM_CLOCK_REFRESH_INTERVAL', 1)

        self.start_thread()

    def __str__(self):
        return "<SystemClock>"

    @property
    def current_datetime(self) -> dict:
        return dict(date=datetime.now().strftime("%Y-%m-%d"),
                    time=datetime.now().strftime("%H:%M:%S"))

    def start_thread(self):
        self.thread = Thread(target=self.worker,
                             name=f"Thread[ {str(self)} ]",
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
                app.kernel().socketio.emit('system_clock', self.current_datetime)
            except BaseException as ex:
                self.app.logger.error('Sending system_clock failed... %s' % str(ex))

            time.sleep(self.refresh_interval)
