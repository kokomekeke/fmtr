import threading
import eventlet
import time
from sqlalchemy import desc
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from collections import deque

from ..base import FlaskExtension

from .dao import BackupDAO
from .dao import windowed_query


class DbBackup(FlaskExtension):
    """
    Daemon service for backing up records to backup server
    """
    DEFAULT_POOL_SIZE = 10
    DEFAULT_INTERVAL = 120  # seconds
    BULK_SIZE = 5000

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.working = False
        self.queue = deque()
        self.pool = eventlet.GreenPool(size=self.pool_size)
        self.state_message = ''

        self.thread = threading.Thread(
            name=f"Thread[{self}]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    @property
    def name(self) -> str:
        return 'Adatbázis replikáció'

    @property
    def info(self) -> dict:
        return dict(
            name=self.name,
            enabled=self.enabled,
            working=self.working,
            measure_run_state=self.measure_run_state,
            measure_result_percent=self.measure_result_percent,
            pool_size=self.pool_size,
            state_message=self.state_message
        )

    @property
    def measure_run_state(self) -> str:
        from app.models import (
            MeasureRun,
            BackupState
        )

        with self.db_context() as session:
            backed_up_cnt = session.query(MeasureRun).filter_by(backup_state=BackupState.SUCCESS).count()
            all_cnt = session.query(MeasureRun).count()

            return f"{round(backed_up_cnt / all_cnt * 100, 3)} % ( {backed_up_cnt}/{all_cnt} )"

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

    def get_measure_runs(self):
        from app.models import db_session
        from app.models import (
            MeasureRun,
            BackupState
        )
        return db_session.query(MeasureRun)\
            .filter_by(backup_state=BackupState.DEFAULT)\
            .order_by(MeasureRun.start_at.desc())\
            .limit(self.BULK_SIZE).all()

    def get_measure_results(self, older_than):
        from app.models import db_session
        from app.models import (
            MeasureResult,
            BackupState
        )
        self.state_message = "MeasureResultok betöltése folyamatban"
        return db_session.query(MeasureResult) \
            .filter_by(backup_state=BackupState.DEFAULT) \
            .filter(MeasureResult.created_at <= older_than)\
            .order_by(MeasureResult.created_at.desc()) \
            .limit(self.BULK_SIZE).all()

    def replicate(self):
        with self.app.app_context():
            from app.models import db_session
            from app.models import (
                Measure,
                BackupState
            )
            self.working = True

            measures = db_session.query(Measure).filter_by(backup_state=BackupState.DEFAULT)
            if measures.count() > 0:
                for measure in measures:

                    self.state_message = 'Inserting measures'
                    while self.pool.free() <= 0:
                        time.sleep(1)  # Release GIL to let other threads work

                    self.pool.spawn(
                        function=self.insert_measure,
                        measure_id=measure.id
                    )
                    self.pool.waitall()

            # Measure Runs
            measure_runs = self.get_measure_runs()
            while len(measure_runs) > 0:
                try:

                    self.state_message = 'MeasureRun replikáció folyamatban'
                    self.insert_measure_runs(measure_runs)
                    for measure_run in measure_runs:
                        measure_run.backup_state = BackupState.SUCCESS

                except BaseException as ex:
                    self.state_message = f'Hiba történt MeasureRun replikáció közben: { ex }'
                    self.logger.error(f'Could not replicate measure result { ex }')
                    for item in measure_runs:
                        item.backup_state = BackupState.DEFAULT

                finally:

                    db_session.commit()
                    measure_runs = self.get_measure_runs()

            start = datetime.now()

            # Measure Results
            measure_results = self.get_measure_results(older_than=start)
            while len(measure_results) > 0:
                try:

                    def chunks(l, n):
                        """Yield successive n-sized chunks from l."""
                        for i in range(0, len(l), n):
                            yield l[i:i + n]

                    self.state_message = 'MeasureResult replikáció folyamatban'
                    for chunk in chunks(measure_results, 500):
                        self.pool.spawn(
                            function=self.insert_measure_results,
                            buffer=chunk
                        )

                    self.pool.waitall()

                    for measure_result in measure_results:
                        measure_result.backup_state = BackupState.SUCCESS

                except BaseException as ex:

                    self.state_message = f"Hiba történt MeasureResult replikáció közben: { ex }"
                    self.logger.error(f'Could not replicate measure result { ex }')
                    for item in measure_results:
                        item.backup_state = BackupState.DEFAULT

                finally:

                    db_session.commit()
                    measure_results = self.get_measure_results(older_than=start)


            """
            buffer = []
            measure_runs = db_session.query(MeasureRun) \
                .filter_by(backup_state=BackupState.DEFAULT) \
                .order_by(MeasureRun.start_at.desc())

            for measure_run in windowed_query(measure_runs, MeasureRun.id, 1000):

                buffer.append(measure_run)
                if len(buffer) < 250:
                    continue

                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                try:
                    self.insert_measure_run(buffer)
                    for item in buffer:
                        item.backup_state = BackupState.SUCCESS
                except BaseException as ex:
                    self.logger.error('Could not replicate measure result')
                    for item in buffer:
                        item.backup_state = BackupState.DEFAULT

                db_session.commit()
                buffer.clear()

            # MEASURE RESULTS
            buffer = []
            measure_results = db_session.query(MeasureResult) \
                .filter_by(backup_state=BackupState.DEFAULT) \
                .order_by(desc(MeasureResult.timestamp))
            for measure_result in windowed_query(measure_results, MeasureResult.id, 1000):

                buffer.append(measure_result)
                if len(buffer) < 250:
                    continue

                while self.pool.free() <= 0:
                    time.sleep(1)  # Release GIL to let other threads work

                try:
                    self.insert_measure_result(buffer)
                    for item in buffer:
                        item.backup_state = BackupState.SUCCESS
                except BaseException as ex:
                    self.logger.error('Could not replicate measure result')
                    for item in buffer:
                        item.backup_state = BackupState.DEFAULT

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
            """

            db_session.close_session(thread_id=threading.get_ident())
            self.working = False

    def work(self):
        while True:
            if self.enabled:
                self.replicate()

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

    def insert_measure_runs(self, buffer):
        import psycopg2
        from psycopg2.extras import execute_values
        from app.models import (
            BackupState
        )

        connection = psycopg2.connect(self.target_dsn)
        cursor = connection.cursor()
        try:
            execute_values(
                cur=cursor,
                sql=f"""
                    INSERT INTO measure_runs (
                        id,
                        start_at,
                        measure_id,
                        serialized_parameters,
                        backup_state
                    ) VALUES %s;
                """,
                argslist=[(
                    mr.id,
                    mr.start_at,
                    mr.measure_id,
                    mr.serialized_parameters,
                    BackupState.DEFAULT
                ) for mr in buffer])
            connection.commit()

        except BaseException as ex:
            connection.rollback()
            raise

        finally:
            connection.close()

    def insert_measure_results(self, buffer):
        import psycopg2
        from psycopg2.extras import execute_values
        from app.models import (
            BackupState
        )

        connection = psycopg2.connect(self.target_dsn)
        cursor = connection.cursor()
        try:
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

        except BaseException as ex:
            connection.rollback()
            raise

        finally:
            connection.close()

    """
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
    """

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
