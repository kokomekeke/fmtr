from collections import deque
import threading
import time
import app
from app.models import db_session, Schedule, make_new_session
from app.exceptions import MeasureException


class QueueHandler:
    queue = None
    measure_name = None
    measure = None
    running_job = None

    def __init__(self, measure_name):
        self.queue = deque()
        self.measure_name = measure_name
        self.measure = app.kernel().service(self.measure_name)
        self.emit_queue_change()

    def start_worker(self):
        self.create_worker_thread()
        pass

    def create_worker_thread(self):
        thread = threading.Thread(name='thread_worker_'+self.measure_name, target=self.work)
        thread.daemon = True
        thread.start()

    def work(self):
        make_new_session()
        while True:
            if len(self.queue):
                # print(self.measure_name, len(self.queue), self.queue)
                job = self.queue.pop()
                self.emit_queue_change()
                print("pre run job")
                self.run_job(job)

            # DEBUG
            time.sleep(0.001) # todo Ez kell még, vagy csak debug miatt van bent?

    def add_job(self, schedule_id=None, measure_data=None, run_type=None):
        schedule_db = Schedule.query.get(int(schedule_id))
        self.queue.appendleft({
            'schedule_id': schedule_id,
            'schedule': schedule_db,
            'measure_data': measure_data,
            'run_type': run_type
        })
        self.emit_queue_change()

    def run_job(self, job):
        # ez azért kellett mert a thread miatt
        # flask contexten kívülre került a futás
        # with app.flask_app.app_context():
        self.running_job = job
        self.emit_queue_change()
        try:
            print("run job " + self.measure_name)
            schedule_db = Schedule.query.get(int(job['schedule_id']))
            print(schedule_db.measure)
            self.measure.set_measure(schedule_db.measure)
            print("megvagyunk 1")
            self.measure.config_equipment(config=job['measure_data'])
            print("megvagyunk 2")
            print("pre do meas")
            self.measure.do_measure()
            print("post do meas", self.measure_name)

            self.running_job = None
            self.emit_queue_change()
        except MeasureException as e:
            if job['run_type'] == Schedule.RUN_TYPE_IMMEDIATE:
                raise e
            else:
                # TODO log exception
                print(e)
            pass

    def emit_queue_change(self):
        socket = app.kernel().socketio

        emit_queue = list(self.queue)
        emit_queue.reverse()
        socket.emit('process_queue_'+self.measure_name, dict(
            running_job=self.running_job,
            queue=emit_queue
        ))
