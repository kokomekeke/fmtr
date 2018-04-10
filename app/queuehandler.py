import threading
import time
from collections import deque

import app
from app.exceptions import MeasureException
from app.models import Schedule, db_session

kernel = app.kernel()


class QueueHandler:
    queue = None
    measure_name = None
    measure = None
    running_job = None

    def __init__(self, socketio, measure_name):
        kernel.app.logger.debug("Initialize queue %s" % measure_name)
        self.queue = deque()
        self.measure_name = measure_name
        self.measure = kernel.service(self.measure_name)
        self.emit_queue_change(socketio=socketio)

    def start_worker(self):
        kernel.app.logger.debug("Starting worker for queue %s" % self.measure_name)
        self.create_worker_thread()
        pass

    def create_worker_thread(self):
        kernel.app.logger.debug("Creating worker thread for queue %s" % self.measure_name)
        thread = threading.Thread(name='thread_worker_' + self.measure_name, target=self.work)
        thread.daemon = True
        thread.start()

    def work(self):
        kernel.app.logger.info("Start worker[%s] for queue %s" % (threading.current_thread().name, self.measure_name))
        # current_app.logger.info("Execute worker for queue %s" % self.measure_name)
        while True:
            if len(self.queue):
                # print(self.measure_name, len(self.queue), self.queue)
                job = self.queue.pop()
                self.emit_queue_change(socketio=kernel.socketio)
                # print("pre run job")
                self.run_job(job)

            # DEBUG
            time.sleep(0.001)  # todo Ez kell még, vagy csak debug miatt van bent?
        kernel.app.logger.info("Finished worker for queue %s" % self.measure_name)

    def add_job(self, schedule_id=None, measure_name=None, measure_data=None, run_type=None):
        app.kernel().app.logger.debug("adding a job to the qeueu")
        with app.flask_app.app_context():
            schedule_db = db_session.query(Schedule).get(int(schedule_id))
            self.queue.appendleft({
                'measure_name': measure_name,
                'schedule_id': schedule_id,
                'schedule': schedule_db,
                'measure_data': measure_data,
                'run_type': run_type
            })
            self.emit_queue_change(socketio=kernel.socketio)

    def run_job(self, job):
        print("running the job from the queu")
        # ez azért kellett mert a thread miatt
        # flask contexten kívülre került a futás
        with app.flask_app.app_context():
            self.running_job = job
            self.emit_queue_change(socketio=kernel.socketio)
            try:
                schedule_db = db_session.query(Schedule).get(int(job['schedule_id']))
                self.measure.set_measure(schedule_db.measure)
                self.measure.config_equipment(config=job['measure_data'])
                self.measure.do_measure()

                self.running_job = None
                self.emit_queue_change(kernel.socketio)
            except MeasureException as e:
                if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                    raise e
                else:
                    app.kernel().app.logger.error("an error occured %s" % e)
            except BaseException as e:
                app.kernel().app.logger.error(str(e))
                raise e

    def remove_job(self, schedule_id: int, measure_name: str):
        with app.flask_app.app_context():
            for job in self.queue:
                if job['schedule_id'] == schedule_id:
                    self.queue.remove(job)
                    app.kernel().app.logger.info('Job[%s] removed %s' % (schedule_id, measure_name))
            self.emit_queue_change(socketio=kernel.socketio)


    def emit_queue_change(self, socketio):
        # print("emitting queu change")
        socket = socketio

        emit_queue = list(self.queue)
        emit_queue.reverse()
        socket.emit('process_queue_' + self.measure_name, dict(
            running_job=self.running_job,
            queue=emit_queue
        ))
