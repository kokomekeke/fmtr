import threading
import time
import traceback
from sqlalchemy.orm import joinedload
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
    def __init__(self, socketio, que_id) -> None:
        self.que_id = que_id
        super().__init__()

        self.socket = socketio
        self.queue = deque()

        """ These are set according to the current active job """
        self.running_job = None
        self.measure_service = None

        # Enable all Automatic Jobs on server restart
        self.automatic_jobs = True

        self.emit_state_to_ui()
        self.logger.info("QueueHandler[%d] instance initialized" % self.que_id)

    def __str__(self):
        return "<QueueHandler[%d]>" % self.que_id

    @property
    def distinguised_name(self):
        """
        # FIXME spelling: distinguised --> distinguished
        :return: Textual id of the queue.
        """
        return "queue_%s" % str(self.que_id)

    def start_worker(self):
        self.create_worker_thread()

    def create_worker_thread(self):
        self.logger.info(f"Creating worker thread for {self.__str__}")
        thread = threading.Thread(name=f"Thread[ { str(self) } ]", target=self.work)
        thread.daemon = True
        thread.start()

    def work(self):
        while True:
            if len(self.queue):
                self.logger.info('Number of jobs waiting: %d' % len(self.queue))

                """ Removing upcoming job from Queue and loading into QueueHandler """
                job = self.queue.pop()
                self.emit_state_to_ui()
                self.run_job(job)

            time.sleep(0.001)

    def add_job(self, schedule_id=None, measure_name=None, measure_data=None, run_type=None, eq_name=None):
        """
        Adding a job to the queue of this QueueHandler instance
        :param schedule_id:
        :param measure_name: name of the measure of the job added
        :param measure_data:
        :param run_type:
        :param eq_name:
        :return:
        """
        with app.flask_app.app_context():
            """
            Loading the records related to the job
            """
            equipment = db_session.query(Equipment).filter(Equipment.slug == eq_name).one_or_none()
            schedule = db_session.query(Schedule).filter_by(id=schedule_id).one_or_none()

            if not schedule:
                self.logger.error("Adding job failed, schedule record does not exists with id: %d" % schedule_id)
                self.emit_state_to_ui()
            else:
                self.logger.info("Adding a job[%s][%s] to the queue" % (schedule_id,
                                                                        measure_name))

                new_queue_item = dict(
                    measure_name=measure_name,
                    schedule_id=schedule_id,
                    schedule=schedule,
                    measure_data=measure_data,
                    run_type=run_type,
                    equipment_name=equipment.name
                )

                if run_type == 'immediate':  # Immediate job added after the running job
                    self.queue.append(new_queue_item)

                else:  # Scheduled jobs to the end of the Queue
                    self.queue.appendleft(new_queue_item)

                self.emit_state_to_ui()

                """
                Checking if the length of the Queue is over the limit set in the config
                """
                if len(self.queue) > app.kernel().app.config['MEASURE_QUEUE_OVERFLOW']:
                    event = self.log_event('Mérés torlódás a "%s" mérésben' % eq_name)
                    self.logger.warn(event)

    def run_job(self, job):
        self.logger.info("running the job from the queu" + str(job))

        with app.flask_app.app_context():

            schedule = db_session.query(Schedule).filter_by(id=int(job['schedule_id']))\
                                                 .options(joinedload(Schedule.equipment)).one_or_none()
            equipment = getattr(schedule, 'equipment', None)

            if not schedule or not equipment:
                self.logger.error("Could'nt retrieve schedule or equipment from DB")
                self.running_job = None
                self.emit_state_to_ui()

                schedule_id = job.get('schedule_id', default="Schedule ID is None")
                message = "Could'nt retrieve schedule or equipment from DB (NoneType) %s" % str(schedule_id)

                self.log_event(message=message,
                               equipment_id=None,
                               measure_id=None)

            else:
                eq_name = str(equipment.slug)

                """ Setting the active job and measure in this QueueHandler instance """
                self.measure_service = kernel.service(eq_name)
                self.running_job = job

                """ Update UI, play measure_start Audio alert """
                self.emit_state_to_ui()
                play_alert("measure-sound.wav")

                """
                 Measure Sandbox
                """
                self.logger.debug(f"{str(self)} starting in sandbox")
                try:

                    self.measure_service.set_measure(schedule.measure)
                    self.measure_service.config_equipment(config=job['measure_data'])
                    self.measure_service.do_measure(queue_handler=self)

                except MeasureException as ex:
                    traceback.print_exc()
                    if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                        raise ex
                    else:
                        self.logger.error("an error occured %s" % ex)

                    self.log_event(message='Mérési hiba: %s' % str(ex))

                except OpenError as ex:
                    self.logger.error('QueueHandler hiba:' + str(ex))
                    self.measure_service.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment.id,
                                   measure_id=schedule.measure.id)

                except CommunicationError as ex:
                    self.logger.error('QueueHandler hiba:' + str(ex))
                    self.measure_service.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment.id,
                                   measure_id=schedule.measure.id)

                except BaseException as ex:
                    self.logger.error(str(ex))
                    traceback.print_exc()
                    self.measure_service.set_working(False)
                    self.log_event(message='Hiba mérés közben: %s' % str(ex))

                finally:
                    self.running_job = None
                    self.emit_state_to_ui()

    def remove_job(self, schedule_id=None):
        """
        Remove and stop job of the queue
        :param schedule_id: Id of Schedule
        :return:
        """
        with app.flask_app.app_context():
            if schedule_id is None:
                self.logger.error("Schedule id is not provided, job removal failed...")
                return

            if self.running_job['schedule_id'] == schedule_id:
                """
                Running job removal
                """
                self.measure_service.close()
                self.running_job = None

                self.emit_state_to_ui()
                self.logger.warning("Running Job[%s] killed" % schedule_id)

            else:
                """
                Pending job removal
                """
                for job in list(self.queue):
                    if job['schedule_id'] == schedule_id:
                        self.queue.remove(job)

                        self.emit_state_to_ui()
                        self.logger.warning('Job[%s] removed' % schedule_id)

    def emit_state_to_ui(self):
        """
        Updating the UI with the current state of the Queue.
        :param socketio: socketio server instance from kernel
        :return:
        """

        """
        Building useful log text
        """
        if self.running_job:
            running_job_info_text = "\tEquipment name: %s\n\tMeasure name: %s\n\tRun type: %s" % (
                self.running_job['equipment_name'],
                self.running_job['measure_name'],
                self.running_job['run_type']
            )
        else:
            running_job_info_text = "\tNo running job currently"
        self.logger.debug('\nQueue[%s] UI emit:\nRunning job:\n%s\n%d pending job' % (self.que_id,
                                                                                      running_job_info_text,
                                                                                      len(self.queue)))
        queue_to_emit = list(self.queue)
        queue_to_emit.reverse()

        time.sleep(0.2)
        try:
            self.socket.emit('process_queue_' + str(self.que_id), dict(
                running_job=self.running_job,
                automatic_jobs=self.automatic_jobs,
                queue=queue_to_emit,
            ))
        except BaseException as ex:
            self.logger.error("Unable to update UI with Queue changes (%s)" % str(ex))
