import threading
import time
import traceback
from collections import deque
from app.models import db_session
from app.models import Schedule, Equipment, Measure
import app
from app.common import LoggableMixin
from app.exceptions import MeasureException
from app.exceptions import CommunicationError
from app.exceptions import OpenError

from app.alert import play_alert

kernel = app.kernel()


class QueueHandler(LoggableMixin):
    queue = None
    measure_name = None
    measure = None
    running_job = None
    que_id = None
    que_error_flag = False

    def __init__(self, socketio, que_id) -> None:
        self.queue = deque()

        # TODO the measure_name choosen automatically, somehow we should obtain it

        self.measure_name = str(None)
        self.que_id = str(None)

        super().__init__()

        # self.measure = kernel.service(self.measure_name)
        self.emit_queue_change(socketio=socketio)
        self.logger.info("Initialize queue %s" % str(que_id))

    @property
    def distinguised_name(self):
        """
        # FIXME spelling: distinguised --> distinguished
        Textual id of the queue.
        :return:
        """
        return self.measure_name

    def start_worker(self):
        self.logger.info("Starting worker for queue %s" % self.measure_name)
        self.create_worker_thread()
        pass

    def create_worker_thread(self):
        self.logger.info("Creating worker thread for queue %s" % self.measure_name)
        thread = threading.Thread(name='thread_worker_' + self.measure_name, target=self.work)
        thread.daemon = True
        thread.start()

    def work(self):
        self.logger.info("Start worker[%s] for queue %s" % (threading.current_thread().name, self.measure_name))
        # current_app.logger.info("Execute worker for queue %s" % self.measure_name)
        while True:
            if len(self.queue):
                self.logger.info('[ Queue for %s ]\nLength: %d\n%s' % (str(self.measure_name),
                                                                       len(self.queue),
                                                                       self.queue))
                """
                Removing upcoming JOB from Queue and loading into QueueHandler
                """
                job = self.queue.pop()
                self.emit_queue_change(socketio=kernel.socketio)
                self.run_job(job)

            # TODO: Ez kell még, vagy csak debug miatt van bent?
            # Tipp N°1: Ez azert van hogy neha azert elengedjuk a thread-et.
            time.sleep(0.001)

    def add_job(self, schedule_id=None, measure_name=None, measure_data=None, run_type=None, eq_name=None):

        self.measure_name = eq_name

        equipment = db_session.query(Equipment).filter(Equipment.slug == eq_name).first()

        self.que_id = str(equipment.que_id)

        self.logger.info("adding a job[%s][%s] to the queue[%s]" % (schedule_id, measure_name, self.measure_name))
        with app.flask_app.app_context():
            schedule_db = db_session.query(Schedule).get(int(schedule_id))

            self.queue.appendleft({
                'measure_name': measure_name,
                'schedule_id': schedule_id,
                'schedule': schedule_db,
                'measure_data': measure_data,
                'run_type': run_type,
                'equipment_name': equipment.name
            })
            # TODO before should be have some process_quque_x
            self.emit_queue_change(socketio=kernel.socketio)

            if len(self.queue) > app.kernel().app.config['MEASURE_QUEUE_OVERFLOW']:
                event = self.log_event('Mérés torlódás a "%s" mérésben' % eq_name)
                self.logger.warn(event)

    def run_job(self, job):
        self.logger.info("running the job from the queu" + str(job))

        # TODO request eq_name from schedule db, by schedule_id
        self.que_error_flag = False

        with app.flask_app.app_context():

            schedule = db_session.query(Schedule).filter_by(id=int(job['schedule_id'])).one_or_none()
            equipment = getattr(schedule, 'equipment', None)

            if not schedule or not equipment:
                self.logger.error("Could'nt retrieve schedule or equipment from DB")
                self.running_job = None
                self.emit_queue_change(socketio=kernel.socketio)
                self.que_error_flag = True

                self.log_event(message="Could'nt retrieve schedule or equipment from DB (NoneType)",
                               equipment_id=None,
                               measure_id=None)

            eq_name = str(equipment.slug)

            self.measure = kernel.service(eq_name)
            self.running_job = job

            """
            Update UI, play measure_start Audio alert
            """
            self.emit_queue_change(socketio=kernel.socketio)
            play_alert("measure-sound.wav")

            if not self.que_error_flag:
                try:
                    self.measure.set_measure(schedule.measure)
                    self.measure.config_equipment(config=job['measure_data'])
                    self.measure.do_measure(queue_handler=self)

                except MeasureException as ex:
                    traceback.print_exc()
                    if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                        raise ex
                    else:
                        self.logger.error("an error occured %s" % ex)

                    self.log_event(message='Mérési hiba: %s' % str(ex))

                except OpenError as ex:
                    self.logger.error('QUEUEHANDLER hiba:' + str(ex))
                    self.measure.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment.id,
                                   measure_id=schedule.measure.id)

                except CommunicationError as ex:
                    self.logger.error('QUEUEHANDLER hiba:' + str(ex))
                    self.measure.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment.id,
                                   measure_id=schedule.measure.id)

                except BaseException as ex:
                    self.logger.error(str(ex))
                    traceback.print_exc()
                    self.measure.set_working(False)
                    self.log_event(message='Hiba mérés közben: %s' % str(ex))

                finally:
                    self.running_job = None
                    self.emit_queue_change(socketio=kernel.socketio)

    def remove_job(self, schedule_id: int):
        """
        Remove and stop job of the queue
        :param schedule_id: Id of Schedule
        :param measure_name: Name of measurement
        :return:
        """
        # TODO request eq_name from schedule db

        # self.measure = kernel.service(eq_name)
        with app.flask_app.app_context():
            if self.running_job['schedule_id'] == schedule_id:
                self.measure.close()
                self.running_job = None
                self.logger.warning("Running job %s[%s] killed" % (self.measure_name, schedule_id))
            else:
                for job in list(self.queue):
                    if job['schedule_id'] == schedule_id:
                        self.queue.remove(job)
                        self.logger.info('Job[%s] removed %s' % (schedule_id, self.measure_name))
            self.emit_queue_change(socketio=kernel.socketio)

    def emit_queue_change(self, socketio):
        """
        Updating the UI with the current state of the Queue.
        :param socketio: socketio server instance from kernel
        :return:
        """
        self.logger.debug('Queue[%s] emit changes: running %s, count of waiting jobs %s' % (self.measure_name,
                                                                                            self.running_job,
                                                                                            len(self.queue)))
        queue_to_emit = list(self.queue)
        queue_to_emit.reverse()

        # TODO: Do we really need this here? (it is possible)
        time.sleep(0.2)

        socketio.emit('process_queue_' + str(self.que_id), dict(
            running_job=self.running_job,
            queue=queue_to_emit,
        ))
