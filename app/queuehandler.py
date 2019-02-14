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
    que_id=None

    def __init__(self, socketio, que_id) -> None:
        self.queue = deque()

        #TODO the measure_name choosen automatically, somehow we should obtain it

        self.measure_name = str(None)
        self.que_id = str(None)

        super().__init__()

        #self.measure = kernel.service(self.measure_name)
        self.emit_queue_change(socketio=socketio)
        self.logger.info("Initialize queue %s" % str(que_id))

    @property
    def distinguised_name(self):
        """
        Textual id of the queue.
        :return:
        """
        #print('curr meas name:'+str(self.measure_name))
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
                print('curr meas name:'+str(self.measure_name), len(self.queue), self.queue)
                
                job = self.queue.pop()
                self.emit_queue_change(socketio=kernel.socketio)
                # print("pre run job")
                #try:
                self.run_job(job)
                #except MeasureException:
                 #   self.logger.error('RUn JOB not succeded')
            # DEBUG
            time.sleep(0.001)  # todo Ez kell még, vagy csak debug miatt van bent?
        # self.logger.info("Finished worker for queue %s" % self.measure_name)

    def add_job(self, schedule_id=None, measure_name=None, measure_data=None, run_type=None, eq_name=None):

        self.measure_name=eq_name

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
            #TODO before should be have some process_quque_x
            self.emit_queue_change(socketio=kernel.socketio)

            if len(self.queue) > app.kernel().app.config['MEASURE_QUEUE_OVERFLOW']:
                event = self.log_event('Mérés torlódás a "%s" mérésben' % eq_name)
                self.logger.warn(event)

    def run_job(self, job):
        self.logger.info("running the job from the queu"+str(job))
        # ez azért kellett mert a thread miatt
        # flask contexten kívülre került a futás

        # TODO request eq_name from schedule db, by schedule_id
        #print('act runnable que:'+str(self.measure_name))
        self.que_error=False

        with app.flask_app.app_context():

            try:
                schedule_id=((job['schedule_id']))
                schedule_db = db_session.query(Schedule).get(int(schedule_id))

                eq_id=((schedule_db.equipment_id))
                equipment_db = db_session.query(Equipment).get(int(eq_id)) #TODO occured none type
                eq_name=str(equipment_db.slug)

                self.measure = kernel.service(eq_name)

                self.running_job = job
                self.emit_queue_change(socketio=kernel.socketio)
            except AttributeError:
                self.logger.error('ERROR in args')
                self.running_job = None
                self.emit_queue_change(socketio=kernel.socketio)
                self.que_error=True
                #raise MeasureException #we should forget it
                #event_log
                self.log_event(message=str('NONE type problem'),
                               equipment_id=None,
                               measure_id=None)



            play_alert("measure-sound.wav")

            if self.que_error == False:
                try:
                    schedule_db = db_session.query(Schedule).get(int(job['schedule_id']))
                    self.measure.set_measure(schedule_db.measure)
                    self.measure.config_equipment(config=job['measure_data'])
                    self.measure.do_measure(queue_handler=self)
                except MeasureException as e:
                    traceback.print_exc()
                    if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                        raise e
                    else:
                        self.logger.error("an error occured %s" % e)

                    self.log_event(message='Mérési hiba: %s' % str(e))
                except OpenError as ex:
                    self.logger.error('QUEUEHANDLER hiba:'+str(ex))
                    self.measure.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment_db.id,
                                   measure_id=schedule_db.measure.id)
                except CommunicationError as ex:
                    self.logger.error('QUEUEHANDLER hiba:'+str(ex))
                    self.measure.set_working(False)
                    self.log_event(message=str(ex),
                                   equipment_id=equipment_db.id,
                                   measure_id=schedule_db.measure.id)
                except BaseException as e:
                    self.logger.error(str(e))
                    traceback.print_exc()
                    self.measure.set_working(False)

                    self.log_event(message='Hiba mérés közben: %s' % str(e))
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
        # TODO problem not get into this change
        #print('EMMIT QUEUE CHANGE:'+str(self.measure_name))
        '''
        equipment = db_session.query(Equipment).filter(Equipment.slug == self.measure_name).first()
        try:
            measurement_model = db_session.query(Measure).get(equipment.id)
            self.que_id = str(db_session.query(Equipment).get(measurement_model.equipment_id).que_id)
        except AttributeError:
            self.que_id=None

        print('curr id:'+str(self.que_id))
        '''
        #todo make id from name
        #self.que_id = self.que_id = db_session.query(Equipment).get(self.measure.equipment_id)

        socket = socketio

        self.logger.debug('Queue[%s] emit changes: running %s, count of waiting jobs %s' % (
            self.measure_name, self.running_job, len(self.queue)))

        # print('actual running queue in emit:'+str(self.que_id)+','+str(self.running_job)+','+str(self.measure_name))
        emit_queue = list(self.queue)

        emit_queue.reverse()
        time.sleep(0.2)
        self.logger.debug("Queue emitted to Socket: \n JOB: %s \n EMIT_QUEUE: %s" % (str(self.run_job),
                                                                                     str(emit_queue)))
        # FIXME: Elvileg nem kell, de ennek utánna kell még járni
        # if self.running_job and not isinstance(self.running_job["schedule"], dict):
        #    self.running_job["schedule"] = self.running_job["schedule"].to_json()
        socket.emit('process_queue_' + str(self.que_id), dict(
            running_job=self.running_job,
            queue=emit_queue,
        ))
