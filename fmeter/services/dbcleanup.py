import time
import threading
import eventlet

from collections import deque
from datetime import datetime

from .base import FlaskExtension
from flask_babel import gettext as _


class DbCleanup(FlaskExtension):
    """
    Daemon service deleting marked measures from DataBase
    """

    DEFAULT_POOL_SIZE: int = 3  # Default number of workers used ( Pool size )
    DEFAULT_CHECK_INTERVAL: int = 30  # Searching interval (seconds) for marked measurements

    def __init__(self, app):
        FlaskExtension.__init__(self, app=app)

        self.pool = eventlet.GreenPool(size=self.pool_size)
        self.queue = deque()
        self.running_job = None
        self.delete_older_than = 0

        self.thread = threading.Thread(
            name=f"Thread[{self.__class__.__name__}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    @property
    def name(self) -> str:
        return self.localize("Database cleanup")

    @property
    def state(self) -> dict:
        return {
            'name':                   self.name,
            'slug':                   self.slug,
            'running_job':            True if self.running_job else False,
            'enabled':                self.enabled,
            'running_job_name':       self.running_job['name'] if self.running_job else ' - ',
            'number_of_pending_jobs': len(self.queue),
            'pending_jobs':           [item['name'] for item in self.queue],
            'pool_size':              self.pool_size,
            'check_interval':         self.check_interval,
            'delete_older_than':      self.delete_older_than
        }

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
            from fmeter.service_requests import new_event_log
            from fmeter.measurements.factory import MeasureFactory
            from fmeter.models import (
                MeasureRun,
                EventType,
                db_session
            )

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

            time_took = (datetime.now() - begin_ts).total_seconds()
            message = _("%s measure deleted successfully, ( %d qty - %f seconds )" % (measure.name, i, time_took))
            self.app.logger.info(message)
            new_event_log(
                message=message,
                type=EventType.DB_CLEANUP_MEASURE_DELETED
            )

    def delete_results(self, run_id):
        """
        Worker task function to delete measure-run with meaure-results
        :param run_id: Measure-run id
        :return:
        """
        with self.app.app_context():
            from fmeter.models import (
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
        """
        Filter and load the marked measures into self.queue
        :return:
        """
        from fmeter.models import db_session
        from fmeter.models import Measure

        # Clear the Queue
        self.queue.clear()

        measures_to_be_deleted = db_session.query(Measure).filter_by(can_be_deleted=True).all()

        for measure in measures_to_be_deleted:
            self.queue.appendleft({
                'id':   measure.id,
                'name': measure.name
            })
