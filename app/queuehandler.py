
print('IMPORT APP.QUEUEHANDLER')

import threading
import time
from collections import deque

import app
from app.exceptions import MeasureException
from app.models import Schedule, db_session


class QueueHandler:
    print("quehandler class")
    queue = None
    measure_name = None
    measure = None
    running_job = None

    def __init__(self, measure_name):
        app.kernel().app.logger.debug("Initialize queue %s" % measure_name)
        self.queue = deque()
        self.measure_name = measure_name
        self.measure = app.kernel().service(self.measure_name)
        self.emit_queue_change()

    def start_worker(self):
        app.kernel().app.logger.debug("Starting worker for queue %s" % self.measure_name)
        self.create_worker_thread()
        pass

    def create_worker_thread(self):
        app.kernel().app.logger.debug("Creating worker thread for queue %s" % self.measure_name)
        thread = threading.Thread(name='thread_worker_'+self.measure_name, target=self.work)
        thread.daemon = True
        thread.start()

    def work(self):
        # current_app.logger.info("Execute worker for queue %s" % self.measure_name)
        while True:
            if len(self.queue):
                # print(self.measure_name, len(self.queue), self.queue)
                job = self.queue.pop()
                self.emit_queue_change()
                # print("pre run job")
                self.run_job(job)

            # DEBUG
            time.sleep(0.001) # todo Ez kell még, vagy csak debug miatt van bent?
        app.kernel().app.logger.info("Finished worker for queue %s" % self.measure_name)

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
            self.emit_queue_change()

    def run_job(self, job):
        print("running the job from the queu")
        # ez azért kellett mert a thread miatt
        # flask contexten kívülre került a futás
        with app.flask_app.app_context():
            self.running_job = job
            self.emit_queue_change()
            try:
                schedule_db = db_session.query(Schedule).get(int(job['schedule_id']))
                self.measure.set_measure(schedule_db.measure)
                self.measure.config_equipment(config=job['measure_data'])
                self.measure.do_measure()

                self.running_job = None
                self.emit_queue_change()
            except MeasureException as e:
                if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                    raise e
                else:
                    app.kernel().logger.error("an error occured %s" % e)

                pass

    def emit_queue_change(self):
        # print("emitting queu change")
        socket = app.kernel().socketio

        emit_queue = list(self.queue)
        emit_queue.reverse()
        socket.emit('process_queue_'+self.measure_name, dict(
            running_job=self.running_job,
            queue=emit_queue
        ))
