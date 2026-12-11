import threading
import eventlet
import time
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
from datetime import timedelta
from collections import deque

from flask_babel import _

from ..base import FlaskExtension

from .dao import BackupDAO
from .views import bp


class DbReplication(FlaskExtension):
    """
    Background service for backing up records to a remote server
    Thread based, using a GreenPool
    """
    DEFAULT_POOL_SIZE: int = 3
    DEFAULT_INTERVAL: int = 120  # seconds
    BULK_SIZE: int = 1000
    UI_LOG_MAX_LENGTH: int = 500

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.working = False
        self.queue = deque()
        self.pool = eventlet.GreenPool(size=self.pool_size)
        self.log_messages = deque(maxlen=self.UI_LOG_MAX_LENGTH)
        self.state_message = ''

        self.app.register_blueprint(bp)

        print("DBREPLICATIONINITED")

        self.thread = threading.Thread(
            name=f"Thread[<{self.__class__.__name__}>]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    @property
    def name(self) -> str:
        return self.localize("Database replication")

    @property
    def state(self) -> dict:
        return {
            'name':                   self.name,
            'slug':                   self.slug,
            'enabled':                self.enabled,
            'working':                self.working,
            'measure_run_state':      self.measure_run_state,
            'measure_result_percent': self.measure_result_percent,
            'pool_size':              self.pool_size,
            'state_message':          self.state_message,
            'log_messages':           list(self.log_messages)
        }

    @property
    def measure_run_state(self) -> str:
        from fmeter.models import (
            MeasureRun,
            BackupState
        )

        with self.db_context() as session:
            backed_up_cnt = session.query(MeasureRun).filter_by(backup_state=BackupState.SUCCESS).count()
            all_cnt = session.query(MeasureRun).count()

            if all_cnt == 0:
                return ""
            else:
                return f"{round(backed_up_cnt / all_cnt * 100, 3)} % ( {backed_up_cnt}/{all_cnt} )"

    @property
    def measure_result_percent(self) -> str:
        from fmeter.models import (
            MeasureResult,
            BackupState
        )

        with self.db_context() as session:
            backed_up_cnt = session.query(MeasureResult).filter_by(backup_state=BackupState.SUCCESS).count()
            all_cnt = session.query(MeasureResult).count()

            if all_cnt == 0:
                return ""
            else:
                return f"{round(backed_up_cnt / all_cnt * 100, 3) } % ( {backed_up_cnt}/{all_cnt} )"

    @property
    def pool_size(self) -> int:
        return self.DEFAULT_POOL_SIZE

    @property
    def target_dsn(self) -> str:
        from fmeter.models import Setting
        return Setting.get('db_replication_target_dsn')

    def log(self, message="Empty message"):
        self.state_message = message
        self.log_messages.append({
            'timestamp': datetime.now(),
            'message': message
        })

    def get_schedules(self, older_than) -> list:
        from fmeter.models import db_session
        from fmeter.models import (
            Schedule,
            BackupState
        )
        self.log("Ütemezeések betöltése folyamatban")
        return (
            db_session.query(Schedule)
            .filter_by(backup_state=BackupState.DEFAULT)
            .filter(Schedule.created_at <= older_than)
            .order_by(Schedule.created_at.desc())
            .limit(self.BULK_SIZE).all()
        )

    def get_measure_runs(self, older_than) -> list:
        from fmeter.models import db_session
        from fmeter.models import (
            MeasureRun,
            BackupState
        )
        self.log("Mérési futások betöltése folyamatban")
        return (
            db_session.query(MeasureRun)
            .filter_by(backup_state=BackupState.DEFAULT)
            .filter(MeasureRun.start_at <= older_than)
            .order_by(MeasureRun.start_at.desc())
            .limit(self.BULK_SIZE).all()
        )

    def get_measure_results(self, older_than) -> list:
        from fmeter.models import db_session
        from fmeter.models import (
            MeasureResult,
            BackupState
        )
        self.log("Mérési eredmények betöltése folyamatban")

        # Add some extra time to make sure that run exists in replication db
        older_than = older_than - timedelta(minutes=15)

        return (
            db_session.query(MeasureResult)
            .filter_by(backup_state=BackupState.DEFAULT)
            .filter(MeasureResult.created_at <= older_than)
            .order_by(MeasureResult.created_at.desc())
            .limit(self.BULK_SIZE).all()
        )

    @staticmethod
    def alchemy_to_tuple(obj) -> tuple:
        return tuple(getattr(obj, key) for key in obj.__mapper__.c.keys())

    def replicate(self):
        """
        Function making the actual replication happeen
        """


        print('LETSSEE')
        with self.app.app_context():
            from fmeter.models import (
                db_session,
                Measure,
                BackupState
            )
            self.working = True

            # FIXME BackupState.FAILED not handled causing to block the replication
            print("premeasures")
            # getting all the records which are not yet replicated.
            measures = db_session.query(Measure).filter(
                Measure.backup_state.in_([
                    BackupState.DEFAULT,
                    BackupState.FAILED
                ])
            )
            print("postmeasures")

            measure_count = measures.count()
            print("mérésméret:", measure_count)
            # Replicating the measure objects
            if measures.count() > 0:
                print("nagyobbbeza")
                for measure in measures:
                    print("MEASURE TO REPLICATE:", measure.id, measure.name, measure.backup_state)
                    self.log("Inserting measures")

                    while self.pool.free() <= 0:
                        time.sleep(1)  # Release GIL to let other threads work

                    self.pool.spawn(
                        function=self.insert_measure,
                        measure_id=measure.id
                    )
                    self.pool.waitall()

            self.insert(
                type='MeasureRun',
                sql="""
                    INSERT INTO measure_runs (
                        id,
                        start_at,
                        measure_id,
                        serialized_parameters,
                        backup_state
                    ) VALUES %s;
                """,
                get_items=self.get_measure_runs
            )

            time.sleep(5)

            self.insert(
                type='MeasureResult',
                sql="""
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
                get_items=self.get_measure_results,
                min_items=100
            )

            time.sleep(5)
            #
            # self.insert(
            #     type='Schedule',
            #     sql="""
            #         INSERT INTO schedules (
            #             id,
            #             job_id,
            #             measure_id,
            #             equipment_id,
            #             start_date,
            #             end_date,
            #             measure_time,
            #             "type",
            #             run_type,
            #             status,
            #             trigger_metadata,
            #             created_at,
            #             creator,
            #             backup_state
            #         ) VALUES %s;
            #     """,
            #     get_items=self.get_schedules
            # )
            print(1111)
            db_session.close_session(thread_id=threading.get_ident())
            self.working = False

    def work(self):
        while True:
            if self.enabled:
                try:
                    print("try replication")
                    self.replicate()
                except Exception as ex:
                    self.log(f"Általános hiba történt replikáció közben: {ex}")

            time.sleep(self.DEFAULT_INTERVAL)

    def insert(self, type, sql, get_items, min_items=0):
        print('REPLICATION!!!')
        from fmeter.models import (
            db_session,
            BackupState
        )

        start_time = datetime.now()

        self.logger.debug(
            f"[{type}] Replication started, start_time={start_time}, "
            f"min_items={min_items}"
        )

        self.logger.debug(f"[{type}] Calling get_items()")

        items = get_items(older_than=start_time)

        self.logger.debug(
            f"[{type}] get_items() returned {len(items)} items"
        )

        while len(items) > min_items:
            try:

                self.log(
                    f"{type} replikáció folyamatban, "
                    f"elemek száma {len(items)}"
                )

                self.logger.debug(
                    f"[{type}] Connecting to target database"
                )

                print("DSNNNN", self.target_dsn)
                connection = psycopg2.connect(self.target_dsn)

                self.logger.debug(
                    f"[{type}] Database connection established"
                )

                cursor = connection.cursor()

                try:

                    self.logger.debug(
                        f"[{type}] Starting execute_values(), "
                        f"items={len(items)}"
                    )

                    execute_values(
                        cur=cursor,
                        sql=sql,
                        argslist=[
                            self.alchemy_to_tuple(item)
                            for item in items
                        ]
                    )

                    self.logger.debug(
                        f"[{type}] execute_values() completed"
                    )

                    connection.commit()

                    self.logger.debug(
                        f"[{type}] Target database commit completed"
                    )

                    for item in items:
                        item.backup_state = BackupState.SUCCESS

                    self.logger.debug(
                        f"[{type}] {len(items)} items marked as SUCCESS"
                    )

                except BaseException as ex:

                    self.logger.exception(
                        f"[{type}] Replication failed during database operation"
                    )

                    connection.rollback()

                    self.log(
                        f"Hiba történt {type} replikáció közben: {ex}"
                    )

                    for item in items:
                        item.backup_state = BackupState.DEFAULT

                    self.logger.debug(
                        f"[{type}] {len(items)} items marked as DEFAULT"
                    )

                    time.sleep(self.DEFAULT_INTERVAL)

                finally:

                    self.logger.debug(
                        f"[{type}] Committing local db_session"
                    )

                    db_session.commit()

                    self.logger.debug(
                        f"[{type}] Local db_session commit completed"
                    )

                    connection.close()

                    self.logger.debug(
                        f"[{type}] Target database connection closed"
                    )

                    self.logger.debug(
                        f"[{type}] Fetching next batch"
                    )

                    items = get_items(older_than=start_time)

                    self.logger.debug(
                        f"[{type}] Next batch contains {len(items)} items"
                    )


            except BaseException as ex:

                self.logger.exception(

                    f"[{type}] Unexpected replication error"

                )

                time.sleep(self.DEFAULT_INTERVAL)  # ← hiányzó alvás, hogy ne legyen busy-loop

                items = get_items(older_than=start_time)  # ← frissítsük az items-t itt is

        self.state_message = ' - '

    def insert_measure(self, measure_id):
        from fmeter.models import (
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


        print(2222)
        db_session.close_session(thread_id=threading.get_ident())
