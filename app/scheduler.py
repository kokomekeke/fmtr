from app.models import Schedule, db
import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.cron import CronTrigger
import jsonpickle
import app
from app.exceptions import MeasureException


class Scheduler:
    measure = None
    measure_data = None
    schedule_data = None
    scheduler = None

    def __init__(self) -> None:
        super().__init__()
        self.scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler

    def set_measure(self, measure):
        self.measure = measure

    def set_measure_data(self, measure_data):
        self.measure_data = measure_data

    def set_schedule_data(self, schedule_data):
        self.schedule_data = schedule_data

    def schedule(self):
        schedule_db = Schedule()
        schedule_db.start_date = self.schedule_data.start_date.data if self.schedule_data.data[
                                                                           'type'] == 'interval' else self.schedule_data.run_date.data
        schedule_db.end_date = self.schedule_data.end_date.data
        schedule_db.equipment_id = self.measure.equipment_db.id
        schedule_db.measure_time = self.measure_data.interval.data
        schedule_db.created_at = datetime.datetime.now()
        schedule_db.status = True
        schedule_db.measure_metadata = jsonpickle.encode(self.measure_data.data)
        schedule_db.trigger_metadata = jsonpickle.encode(self.schedule_data.data)
        schedule_db.type = self.schedule_data.data['type']

        db.session.add(schedule_db)
        db.session.commit()
        db.session.refresh(schedule_db)

        trigger = self.get_trigger(schedule_db)

        job = self.scheduler.add_job(self.run_job, coalesce=True, trigger=trigger, id=str(schedule_db.id),
                                args=[self.measure, self.measure_data.data])

        schedule_db.job_id = job.id
        db.session.commit()

    def get_trigger(self, schedule_db):
        trigger = None
        if self.schedule_data.data['type'] == 'interval':
            args = {'start_date': schedule_db.start_date,
                    'end_date': schedule_db.end_date,
                    self.schedule_data.data['period_unit']: self.schedule_data.data['period']}
            trigger = IntervalTrigger(**args)

        elif self.schedule_data.data['type'] == 'date':
            args = {'run_date': schedule_db.start_date}
            trigger = DateTrigger(**args)

        return trigger

    @staticmethod
    def run_job(measure, measure_data):
        try:
            print(measure)
            print(measure.is_working())
            print(measure_data)
            measure.config_equipment(config=measure_data)
            measure.do_measure()
        except MeasureException as e:
            print(e)
            pass
