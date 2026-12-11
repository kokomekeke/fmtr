import threading
import time
import traceback
from flask import Flask
from flask_babel import _
from flask_socketio import SocketIO
from flask import jsonify
from sqlalchemy.orm import joinedload
from collections import deque
from fmeter.models import db_session
from fmeter.models import (
    Schedule,
    Equipment,
    Measure
)
import fmeter
from fmeter.common import LoggableMixin
from fmeter.exceptions import (
    MeasureException,
    CommunicationError,
    OpenError
)

from fmeter.alert import play_alert
from fmeter.models import EventType
from fmeter.services.base import FlaskExtension

kernel = fmeter.get_kernel()


class QueueHandler(FlaskExtension):

    def __init__(self, app: Flask, socketio: SocketIO, queue_id: int) -> None:
        self.que_id = queue_id
        FlaskExtension.__init__(self, app=app)

        self.app.add_url_rule(
            rule=f'/api/services/{self.slug}/toggle-automatic-jobs',
            endpoint=f"api_{self.slug}_toggle_automatic_jobs",
            view_func=self.toggle_automatic_jobs
        )

        self.socket = socketio
        self.queue = deque()

        # These are set according to the current active job
        self.running_job = None
        self.measure_service = None

        # Enable all Automatic Jobs on server restart
        self.automatic_jobs = True

        self.emit_state_to_ui()
        self.logger.info(f"QueueHandler[{ self.que_id }] instance initialized")

        self.thread = threading.Thread(
            name=f"{self.__class__.__name__}[{ self.que_id }]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    def __str__(self):
        return f"<QueueHandler[{ self.que_id }]>"

    @property
    def log_name(self) -> str:
        """
        :return: Textual id of the queue.
        """
        return f"{self.name}( {self.que_id} )"

    @property
    def slug(self) -> str:
        return f"queue_handler_{self.que_id}"

    @property
    def overflow_handling_trigger_value(self):
        return fmeter.get_kernel().app.config.get('MEASURE_QUEUE_OVERFLOW') or 10

    def toggle_automatic_jobs(self):
        self.automatic_jobs = not self.automatic_jobs

        if self.automatic_jobs:
            msg = _('Automatic schedules enabled on %(queue_id)d', queue_id=self.que_id)
        else:
            msg = _('Automatic schedules disabled on %(queue_id)d', queue_id=self.que_id)

        return jsonify(message=msg)

    def work(self):
        while True:
            if len(self.queue):
                self.logger.info(f"Number of jobs waiting: { len(self.queue) }")

                """ Removing upcoming job from Queue and loading into QueueHandler """
                job = self.queue.pop()
                self.emit_state_to_ui()
                self.run_job(job)

            time.sleep(0.5)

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
        with fmeter.flask_app.app_context():
            """
            Loading the records related to the job
            """
            equipment = db_session.query(Equipment).filter(Equipment.slug == eq_name).one_or_none()
            schedule = db_session.query(Schedule).filter_by(id=schedule_id).one_or_none()

            if not schedule:
                self.logger.error(f"Adding job failed, schedule record does not exists with id: {schedule_id}")
                self.emit_state_to_ui()
            else:
                """
                Checking if the length of the Queue is over the limit set in the config
                """
                if len(self.queue) + 1 > self.overflow_handling_trigger_value:
                    event = self.log_event(
                        f"Measure overflow in {eq_name} measure",
                        event_type=EventType.QUEUE_OVERFLOW
                    )
                    self.logger.warn(event)
                else:

                    self.logger.info(f"Adding a job[{schedule_id}][{measure_name}] to the queue")

                    new_queue_item = {
                        'measure_name':   measure_name,
                        'schedule_id':    schedule_id,
                        'schedule':       schedule,
                        'measure_data':   measure_data,
                        'run_type':       run_type,
                        'equipment_name': equipment.name
                    }

                    if run_type == 'immediate':  # Immediate job added after the running job
                        self.queue.append(new_queue_item)
                    else:  # Scheduled jobs to the end of the Queue if not disabled
                        if self.automatic_jobs:
                            self.queue.appendleft(new_queue_item)

                self.emit_state_to_ui()

    def run_job(self, job):
        with fmeter.flask_app.app_context():
            schedule = db_session.query(Schedule).filter_by(id=int(job['schedule_id']))\
                                                 .options(joinedload(Schedule.equipment)).one_or_none()

            print('schedule:', schedule)
            equipment = getattr(schedule, 'equipment', None)
            print('equip', equipment)

            if not schedule or not equipment:
                self.logger.error("Couldn't retrieve schedule or equipment from DB")
                self.running_job = None
                self.emit_state_to_ui()

                schedule_id = job.get('schedule_id', default="Schedule ID is None")
                print('id: ', schedule_id)
                message = "Couldn't retrieve schedule or equipment from DB (NoneType) %s" % str(schedule_id)

                self.log_event(
                    message=message,
                    equipment_id=None,
                    measure_id=None
                )

            else:
                eq_name = str(equipment.slug)
                print('eq_name', eq_name)
                """ Setting the active job and measure in this QueueHandler instance """
                self.measure_service = kernel.service(eq_name)
                self.running_job = job

                """ Update UI, play measure_start Audio alert """
                self.emit_state_to_ui()

                """
                 Measure Sandbox
                """
                self.logger.debug(f"{str(self)} starting in sandbox")
                try:
                    print('smeasure: ', schedule.measure)
                    print('job[', job['measure_data'])
                    self.measure_service.set_measure(schedule.measure)
                    self.measure_service.config_equipment(config=job['measure_data'])
                    self.measure_service.do_measure(queue_handler=self)

                except MeasureException as ex:
                    traceback.print_exc()
                    if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                        raise ex
                    else:
                        self.logger.error(f"MeasureException: { str(ex) }")

                    self.log_event(message='Mérési hiba: %s' % str(ex))

                except OpenError as ex:
                    self.logger.error(f"QueueHandler: { str(ex) }")
                    self.measure_service.set_working(False)
                    self.log_event(
                        message=str(ex),
                        equipment_id=equipment.id,
                        measure_id=schedule.measure.id,
                        event_type=EventType.OPEN_RESOURCE_ERROR
                    )

                except CommunicationError as ex:
                    self.logger.error(f"QueueHandler: { str(ex) }")
                    self.measure_service.set_working(False)
                    self.log_event(
                        message=str(ex),
                        equipment_id=equipment.id,
                        measure_id=schedule.measure.id,
                        event_type=EventType.COMMUNICATION_ERROR
                    )

                except BaseException as ex:
                    """
                    Any unhandled exception catched at this level
                    """
                    self.logger.error(str(ex))
                    self.measure_service.set_working(False)

                    self.log_event(
                        message="Ismeretlen hibajelenség",
                        event_type=EventType.MEASURE_EXCEPTION,
                        exception_traceback=traceback.format_exc()
                    )

                finally:
                    self.running_job = None
                    self.emit_state_to_ui()

    def remove_job(self, schedule_id=None):
        """
        Remove and stop job of the queue
        :param schedule_id: Id of Schedule
        :return:
        """
        with fmeter.flask_app.app_context():
            if schedule_id is None:
                self.logger.error("Schedule id is not provided, job removal failed...")
                return

            # Stored schedule ids are integers; normalize so a string id coming
            # from the request layer still matches.
            try:
                schedule_id = int(schedule_id)
            except (TypeError, ValueError):
                pass

            if self.running_job is not None and self.running_job['schedule_id'] == schedule_id:
                """
                Running job removal
                """
                self.measure_service.close()
                self.running_job = None

                self.emit_state_to_ui()
                self.logger.warning(f"Running Job[{ schedule_id }] killed")

            else:
                """
                Pending job removal
                """
                for job in list(self.queue):
                    if job['schedule_id'] == schedule_id:
                        self.queue.remove(job)

                        self.emit_state_to_ui()
                        self.logger.warning(f"Job[{ schedule_id }] removed")

    @property
    def state(self) -> dict:
        queue_to_emit = list(self.queue)
        queue_to_emit.reverse()

        return {
            'running_job':    self.running_job,
            'automatic_jobs': self.automatic_jobs,
            'pending_jobs':   queue_to_emit
        }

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
        try:
            self.socket.emit(f"process_queue_{self.que_id}", self.state)
        except BaseException as ex:
            self.logger.error(f"Unable to update UI with Queue changes ({ex})")
