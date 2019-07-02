import threading
import eventlet
import time
from sqlalchemy import desc
from collections import deque

from ..base import FlaskExtension

from .dao import BackupDAO
from .dao import windowed_query


class DbBackup(FlaskExtension):
    """
    Daemon service for backing up records to backup server
    """
    DEFAULT_POOL_SIZE = 25
    DEFAULT_INTERVAL = 120  # seconds

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.working = False
        self.queue = deque()
        self.pool = eventlet.GreenPool(size=self.pool_size)

        self.thread = threading.Thread(
            name=f"Thread[{self}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    @property
    def name(self) -> str:
        return 'DB backup'

    @property
    def info(self) -> dict:
        return dict(
            name=self.name,
            enabled=self.enabled,
            working=self.working,
            measure_result_percent=self.measure_result_percent,
            pool_size=self.pool_size
        )

    @property
    def measure_result_percent(self) -> str:
        from app.models import (
            MeasureResult,
            BackupState
        )

        with self.db_context() as session:
            backed_up_cnt = session.query(MeasureResult).filter_by(backup_state=BackupState.SUCCESS).count()
            all_cnt = session.query(MeasureResult).count()

            return f"{round(backed_up_cnt / all_cnt * 100, 3) } % ( {backed_up_cnt}/{all_cnt} )"

    @property
    def pool_size(self) -> int:
        return self.DEFAULT_POOL_SIZE

    @property
    def target_dsn(self) -> str:
        from app.models import Setting
        return Setting.get('db_backup_target_dsn')

    def fetch_backup_jobs(self):
        with self.app.app_context():
            from app.models import db_session
            from app.models import (
                Measure,
                MeasureRun,
                MeasureResult,
                Schedule,
                BackupState
            )

            # Query rows which are not yet backed up

            #
            # schedules = db_session.query(Schedule.id).filter_by(backup_state=BackupState.DEFAULT)

            self.working = True

            measures = db_session.query(Measure).filter_by(backup_state=BackupState.DEFAULT)
            for measure in windowed_query(measures, Measure.id, 1000):
                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                self.pool.spawn(
                    function=self.insert_measure,
                    measure_id=measure.id
                )
                self.pool.waitall()

            measure_runs = db_session.query(MeasureRun).filter_by(backup_state=BackupState.DEFAULT)
            for measure_run in windowed_query(measure_runs, MeasureRun.id, 1000):
                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                self.pool.spawn(
                    function=self.insert_measure_run,
                    measure_run_id=measure_run.id
                )
            self.pool.waitall()

            def insert(buffer):
                connection = psycopg2.connect(self.DEFAULT_TARGET_DSN)
                cursor = connection.cursor()
                execute_values(
                    cur=cursor,
                    sql=f"""
                    INSERT INTO measure_results (
                        id,
                        measure_run_id,
                        results,
                        chart_data,
                        serialized_additional_calculation,
                        serialized_markers,
                        created_at,
                        backup_state
                    ) VALUES %s;
                """,
                    argslist=[(
                        mr.id,
                        mr.measure_run_id,
                        mr.results,
                        mr.chart_data,
                        mr.serialized_additional_calculation,
                        mr.serialized_markers,
                        mr.created_at,
                        BackupState.DEFAULT
                    ) for mr in buffer])
                connection.commit()
                connection.close()

            buffer = []
            measure_results = db_session.query(MeasureResult) \
                .filter_by(backup_state=BackupState.DEFAULT) \
                .order_by(desc(MeasureResult.timestamp))
            for measure_result in windowed_query(measure_results, MeasureResult.id, 500):
                import psycopg2
                from psycopg2.extras import execute_values
                from app.models import (
                    BackupState
                )

                buffer.append(measure_result)
                if len(buffer) < 250:
                    continue

                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                self.pool.spawn(
                    function=insert,
                    buffer=buffer
                )
                self.pool.waitall()

                for item in buffer:
                    item.backup_state = BackupState.SUCCESS

                db_session.commit()
                buffer.clear()

            # Schedule
            schedules = db_session.query(Schedule).filter_by(backup_state=BackupState.DEFAULT)
            for schedule in windowed_query(schedules, Schedule.id, 1000):
                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                self.pool.spawn(
                    function=self.insert_schedule,
                    schedule_id=schedule.id
                )
            self.pool.waitall()

            db_session.close_session(thread_id=threading.get_ident())
            self.working = False

    def work(self):
        while True:
            if self.enabled:
                self.fetch_backup_jobs()

            time.sleep(self.DEFAULT_INTERVAL)

    def insert_measure(self, measure_id):
        from app.models import (
            BackupState,
            Measure,
            db_session
        )

        measure = db_session.query(Measure).get(measure_id)

        try:
            BackupDAO.insert_measure(measure, self.target_dsn)
            measure.backup_state = BackupState.SUCCESS
            self.logger.debug(f"Successfully backed up measure: {measure.id} - {measure.name}")
        except BaseException as ex:
            measure.backup_state = BackupState.FAILED
            self.logger.error(f"Failed backing up measure: {measure.id}\n{ex}")
        finally:
            db_session.commit()

        db_session.close_session(thread_id=threading.get_ident())

    def insert_measure_run(self, measure_run_id):
        from app.models import (
            BackupState,
            MeasureRun,
            db_session
        )

        measure_run = db_session.query(MeasureRun).get(measure_run_id)

        try:
            BackupDAO.insert_measure_run(measure_run, self.target_dsn)
            measure_run.backup_state = BackupState.SUCCESS
            self.logger.debug(f"Successfully backed up measure_run: {measure_run.id}")
        except BaseException as ex:
            measure_run.backup_state = BackupState.FAILED
            self.logger.error(f"Failed backing up measure_run: {measure_run.id}\n{ex}")
        finally:
            db_session.commit()

        db_session.close_session(thread_id=threading.get_ident())

    def insert_measure_result(self, measure_result_id):
        from app.models import (
            BackupState,
            MeasureResult,
            db_session
        )

        measure_result = db_session.query(MeasureResult).get(measure_result_id)

        try:
            BackupDAO.insert_measure_result(measure_result, self.target_dsn)
            measure_result.backup_state = BackupState.SUCCESS
            self.logger.debug(f"Successfully backed up measure_result: {measure_result.id}")
        except BaseException as ex:
            measure_result.backup_state = BackupState.FAILED
            self.logger.error(f"Failed backing up measure_result: {measure_result.id}\n{ex}")
        finally:
            db_session.commit()

        db_session.close_session(thread_id=threading.get_ident())

    def insert_schedule(self, schedule_id):
        from app.models import (
            BackupState,
            Schedule,
            db_session
        )

        schedule = db_session.query(Schedule).get(schedule_id)

        try:
            BackupDAO.insert_schedule(schedule, self.target_dsn)
            schedule.backup_state = BackupState.SUCCESS
            self.logger.debug(f"Successfully backed up measure_result: {schedule.id}")
        except BaseException as ex:
            schedule.backup_state = BackupState.FAILED
            self.logger.error(f"Failed backing up measure_run: {schedule.id}\n{ex}")
        finally:
            db_session.commit()

        db_session.close_session(thread_id=threading.get_ident())
