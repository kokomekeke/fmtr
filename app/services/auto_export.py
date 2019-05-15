import threading
from collections import deque


class AutoExportService:
    """
    Daemon service exporting
    """
    app = None  # App proxy to be used inside this class
    logger = None
    queue = None
    thread = None

    def __init__(self, app=None):
        if app:
            self.init_app(app)

    def init_app(self, app):
        # Registering as an application
        if not hasattr(app, 'extensions'):
            app.extensions = {}

        app.extensions['cleanup_service'] = self
        app.cleanup_service = self

        self.app = app
        self.logger = app.logger
        self.queue = deque()

        # Setup thread
        self.thread = self.create_worker_thread()
        self.thread.start()

    def __str__(self):
        return '<AutoExportService>'

    def create_worker_thread(self):
        self.logger.info(f"Creating worker thread for {self}")
        return threading.Thread(
            name=f"Thread[ {self} ]",
            target=self.work,
            daemon=True
        )

    def work(self):
        pass