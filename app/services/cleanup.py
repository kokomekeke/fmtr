import time
import threading
import eventlet

from collections import deque
from datetime import datetime

from .base import FlaskService


class CleanupService(FlaskService):
    """
    Daemon service deleting marked measures from DataBase
    """

    DEFAULT_POOL_SIZE = 5  # Default number of workers used ( Pool size )
    DEFAULT_CHECK_INTERVAL = 30  # Searching interval (seconds) for marked measurements

    def __init__(self, app):
        FlaskService.__init__(self, app=app)

        self.pool = eventlet.GreenPool(size=self.pool_size)
        self.queue = deque()
        self.running_job = None

        self.thread = threading.Thread(
            name=f"Thread[ { str(self) } ]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return '<CleanupService>'

    @property
    def info(self) -> dict:
        return dict(
            name=str(self),
            running_job=True if self.running_job else False,
            enabled=self.enabled,
            running_job_name=self.running_job['name'] if self.running_job else 'Nincs aktív feladat',
            number_of_pending_jobs=len(self.queue),
            pending_jobs=[item['name'] for item in self.queue],
            pool_size=self.pool_size,
            check_interval=self.check_interval,
        )

    @property
    def pool_size(self) -> int:
        return self.app.config.get('FMETER_CLEANUP_SERVICE_POOL_SIZE') or self.DEFAULT_POOL_SIZE

    @property
    def check_interval(self) -> int:
        return self.app.config.get('FMETER_CLEANUP_SERVICE_CHECK_INTERVAL') or self.DEFAULT_CHECK_INTERVAL

    def work(self):
        while True:
            self.load_measures_to_delete()

            if len(self.queue) >= 1 and self.enabled:

                self.logger.info(f"Number of jobs waiting: { len(self.queue) }")
                self.running_job = self.queue.pop()

                try:
                    self.delete_measurement(measure_id=self.running_job['id'])
                    self.running_job = None

                except BaseException as exception:
                    self.queue.appendleft(self.running_job)
                    self.running_job = None

                    self.logger.error(f"{self}: Failed to delete measurement ({exception})")

            time.sleep(self.check_interval)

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

                # Delete the run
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

        # Clear the Queue
        self.queue.clear()

        measures_to_be_deleted = db_session.query(Measure).filter_by(can_be_deleted=True).all()

        for measure in measures_to_be_deleted:
            self.queue.appendleft(dict(
                id=measure.id,
                name=measure.name
            ))
