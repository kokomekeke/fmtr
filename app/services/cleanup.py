import time
import threading
import eventlet

from collections import deque
from datetime import datetime


class CleanupService:
    """
    Daemon service deleting marked measures
    """
    app = None  # App proxy to be used inside this class
    logger = None
    queue = None
    running_job = None
    thread = None
    pool = None

    DELETE_WORKERS = 5  # Num of eventlet workers used
    CHECK_INTERVAL = 30  # Searching interval (seconds) for marked measurements

    service_enabled = True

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

        # Set config values
        self.DELETE_WORKERS = self.app.config.get('FMETER_DELETE_WORKERS') or self.DELETE_WORKERS
        self.CHECK_INTERVAL = self.app.config.get('FMETER_CHECK_INTERVAL') or self.CHECK_INTERVAL

        self.pool = eventlet.GreenPool(size=self.DELETE_WORKERS)

        # Setup thread
        self.thread = self.create_worker_thread()
        self.thread.start()

    def __str__(self):
        return '<CleanupService>'

    def create_worker_thread(self):
        self.logger.info(f"Creating worker thread for {self.__str__}")
        return threading.Thread(
            name=f"Thread[ { str(self) } ]",
            target=self.work,
            daemon=True
        )

    def work(self):
        while True:
            self.load_measures_to_delete()

            if len(self.queue) >= 1 and self.service_enabled:
                self.logger.info('Number of jobs waiting: %d' % len(self.queue))
                self.running_job = self.queue.pop()

                try:
                    self.delete_measurement(measure_id=self.running_job['id'])
                    self.running_job = None

                except BaseException as exception:
                    self.queue.appendleft(self.running_job)
                    self.running_job = None

                    self.logger.error(f"{self}: Failed to delete measurement ({exception})")

            time.sleep(self.CHECK_INTERVAL)

    def delete_measurement(self, measure_id):
        with self.app.app_context():
            from app.service_requests import new_event_log
            from app.measurements.factory import MeasureFactory
            from app.models import (
                MeasureRun,
                db_session
            )

            try:
                begin_ts = datetime.now()

                runs = db_session.query(MeasureRun).filter(MeasureRun.measure_id == measure_id)

                i = 0
                for run in runs:

                    # TODO: Éles környezetben kiprobalni hogy kell-e
                    while self.pool.free() <= 0:
                        time.sleep(1)  # Release GIL to let other threads work

                    self.pool.spawn(self.delete_results, run.id)

                    i += 1

                self.pool.waitall()

                measure = MeasureFactory.delete(measure_id)
                end_ts = datetime.now()

                time_took = (end_ts - begin_ts).total_seconds()

                self.app.logger.info("Measure id=%s, name=%s deleted (took %s seconds)." % (
                    measure.id,
                    measure.name,
                    (end_ts - begin_ts).total_seconds()
                ))

                new_event_log(
                    message=f"{measure.name} törölve, ( {i} db - {time_took} másodperc )"
                )

            except BaseException as e:
                self.app.logger.error(str(e))
                # traceback.print_exc()

    def delete_results(self, run_id):
        """
        Worker task function to delete measure-run with meaure-results
        :param run_id: Measure-run id
        :return:
        """
        with self.app.app_context():
            from app.models import (
                MeasureRun,
                MeasureResult,
                db_session
            )

            try:

                # Delete results
                results_to_delete = db_session.query(MeasureResult).filter_by(measure_run_id=run_id)
                results_to_delete.delete()

                # Delete the  run
                run_to_delete = db_session.query(MeasureRun).filter_by(id=run_id)
                run_to_delete.delete()

                # Store to DB
                db_session.commit()
                db_session.close_session(thread_id=threading.get_ident())

            except BaseException as e:
                self.app.logger.error(str(e))

    def load_measures_to_delete(self):
        from app.models import db_session
        from app.models import Measure

        measures_to_be_deleted = db_session.query(Measure).filter_by(can_be_deleted=True).all()

        for measure in measures_to_be_deleted:

            if self.running_job is None or self.running_job['id'] != measure.id:  # Checking for duplicate insert
                self.queue.appendleft(dict(
                    id=measure.id,
                    name=measure.name
                ))
