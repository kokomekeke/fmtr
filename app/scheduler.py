import datetime
from datetime import timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
import jsonpickle
import app
from app.exceptions import MeasureException
from app.models import Schedule, ScheduledJob, db_session, db
import pytz
from sqlalchemy import or_


class Scheduler:
    measure = None
    measure_time = 0
    measure_data = None
    schedule_data = None
    scheduler = None
    errors = None
    run_type = Schedule.RUN_TYPE_SCHEDULED

    def __init__(self) -> None:
        super().__init__()
        self.scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
        self.errors = {}

    def set_immediate_run_type(self):
        self.run_type = Schedule.RUN_TYPE_IMMEDIATE

    def set_measure(self, measure):
        self.measure = measure

    def set_measure_data(self, measure_data):
        self.measure_data = measure_data

    def set_schedule_data(self, schedule_data):
        self.schedule_data = schedule_data

    def schedule(self):
        schedule_db = Schedule()

        if self.schedule_data.data['type'] == 'interval':
            schedule_db.start_date = self.schedule_data.start_date.data
            schedule_db.end_date = self.schedule_data.end_date.data
        else:
            schedule_db.start_date = self.schedule_data.run_date.data
            schedule_db.end_date = self.schedule_data.run_date.data + timedelta(seconds=self.measure_time)

        schedule_db.equipment_id = self.measure.equipment_db.id
        schedule_db.measure_time = self.measure_time
        schedule_db.run_type = self.run_type
        schedule_db.created_at = datetime.datetime.now()
        schedule_db.status = True
        schedule_db.measure_metadata = jsonpickle.encode(self.measure_data.data)
        schedule_db.trigger_metadata = jsonpickle.encode(self.schedule_data.data)
        schedule_db.type = self.schedule_data.data['type']

        db.session.add(schedule_db)
        db.session.commit()
        db.session.refresh(schedule_db)

        if self.run_type == Schedule.RUN_TYPE_SCHEDULED:
            trigger = self.get_trigger(schedule_db.start_date, schedule_db.end_date)
            job = self.scheduler.add_job(self.run_job, coalesce=True, trigger=trigger, id=str(schedule_db.id),
                                         args=[schedule_db.id, self.measure.name, self.measure_data.data, self.run_type])
            schedule_db.job_id = job.id
            db.session.commit()
        else:
            self.run_job(schedule_db.id, self.measure.name, self.measure_data.data, self.run_type)

    def get_trigger(self, start_date, end_date=None):
        trigger = None
        if self.schedule_data.type.data == 'interval':
            args = {'start_date': start_date,
                    'end_date': end_date,
                    self.schedule_data.period_unit.data: self.schedule_data.period_value.data}
            trigger = IntervalTrigger(**args)

        elif self.schedule_data.type.data == 'date':
            args = {'run_date': start_date}
            trigger = DateTrigger(**args)

        return trigger

    def set_measure_time(self, measure_time):
        self.measure_time = measure_time

    def validate_schedule_period_in_measure_time(self):
        if self.schedule_data.data['type'] == 'interval':
            delta = {
                self.schedule_data.data['period_unit']: float(self.schedule_data.data['period_value'])
            }
            if self.measure_time > timedelta(**delta).total_seconds():
                self.errors['sched_interval_period_value'] = [
                    'Period can\'t be shorter than measurement runtime. Measure time will be at least ' +
                    str(self.measure_time) + ' seconds.']

    def validate_exact_date_overlap(self):
        # validating exact date schedule
        current_job_start = pytz.utc.localize(self.schedule_data.data['run_date'])
        current_job_end = current_job_start + timedelta(seconds=self.measure_time)

        equipment_schedules = Schedule.query.outerjoin(Schedule.job) \
            .filter((Schedule.end_date >= current_job_start) | (Schedule.end_date == None)) \
            .filter(Schedule.start_date <= current_job_end) \
            .filter(Schedule.equipment_id == self.measure.equipment_db.id)

        equipment_schedules = equipment_schedules.all()
        self.errors['sched_date_run_date'] = []
        for schedule in equipment_schedules:
            job = self.scheduler.get_job(schedule.job_id)
            if job is None:
                # ha nincs job és mégis beleesik a start-end datebe, akkor jelenleg fut
                run_start = schedule.start_date.replace(tzinfo=pytz.UTC)
                run_end = run_start + timedelta(seconds=schedule.measure_time)
                if (current_job_start <= run_start <= current_job_end) \
                        or (current_job_start <= run_end <= current_job_end):
                    self.errors['sched_date_run_date'].append('<b>Schedule overlap detected.</b> '
                                                              'Another measure is running from ' +
                                                              run_start.strftime('%Y-%m-%d %H:%M:%S') +
                                                              ' till ' + run_end.strftime('%Y-%m-%d %H:%M:%S') +
                                                              ' and current scheduled job should be running from ' +
                                                              current_job_start.strftime('%Y-%m-%d %H:%M:%S') +
                                                              ' till ' + current_job_end.strftime('%Y-%m-%d %H:%M:%S'))
            else:
                runtimes = job._get_run_times(current_job_end)

                for run_start in runtimes:
                    run_start = run_start.replace(tzinfo=pytz.UTC)
                    run_end = run_start + timedelta(seconds=schedule.measure_time)

                    if (current_job_start <= run_start <= current_job_end) \
                            or (current_job_start <= run_end <= current_job_end):
                        self.errors['sched_date_run_date'].append('<b>Schedule overlap detected.</b> '
                                                                  'Another measure will be running from ' +
                                                                  run_start.strftime('%Y-%m-%d %H:%M:%S') +
                                                                  ' till ' + run_end.strftime('%Y-%m-%d %H:%M:%S') +
                                                                  ' and current scheduled job should be running from ' +
                                                                  current_job_start.strftime('%Y-%m-%d %H:%M:%S') +
                                                                  ' till ' + current_job_end.strftime('%Y-%m-%d %H:%M:%S'))

        if len(self.errors['sched_date_run_date']) <= 0:
            del self.errors['sched_date_run_date']

    def _get_periodical_run_times(self, start_date, end_date, trigger):
        run_times = []
        next_run_time = start_date
        while next_run_time and next_run_time <= end_date:
            run_times.append(next_run_time)
            next_run_time = trigger.get_next_fire_time(next_run_time, end_date)

        return run_times

    def validate_periodical_overlap(self):
        # validating periodical schedule
        _start_date = self.schedule_data.start_date.data.replace(tzinfo=pytz.UTC)
        _end_date = self.schedule_data.end_date.data.replace(tzinfo=pytz.UTC)
        trigger = self.get_trigger(_start_date, _end_date)
        runtimes = self._get_periodical_run_times(_start_date, _end_date, trigger)

        self.errors['sched_date_run_date'] = {}
        for rt in runtimes:
            current_job_start = rt.replace(tzinfo=pytz.UTC)
            current_job_end = current_job_start + timedelta(seconds=self.measure_time)

            equipment_schedules = Schedule.query.join(Schedule.job) \
                .filter((Schedule.end_date >= current_job_start) | (Schedule.end_date == None)) \
                .filter(Schedule.start_date <= current_job_end) \
                .filter(Schedule.equipment_id == self.measure.equipment_db.id)

            equipment_schedules = equipment_schedules.all()

            for schedule in equipment_schedules:
                if schedule.id in self.errors['sched_date_run_date']:
                    break
                job = self.scheduler.get_job(schedule.job_id)
                runtimes = job._get_run_times(current_job_end)

                for run_start in runtimes:
                    run_start = run_start.replace(tzinfo=pytz.UTC)
                    run_end = run_start + timedelta(seconds=schedule.measure_time)

                    if (current_job_start <= run_start <= current_job_end) \
                            or (current_job_start <= run_end <= current_job_end):

                        self.errors['sched_date_run_date'][schedule.id] = \
                            '<b>Schedule overlap detected.</b> Another measure will be running from ' \
                            + run_start.strftime('%Y-%m-%d %H:%M:%S') + ' till ' \
                            + run_end.strftime('%Y-%m-%d %H:%M:%S') \
                            + ' and current scheduled job should be running from ' \
                            + current_job_start.strftime('%Y-%m-%d %H:%M:%S') + ' till ' \
                            + current_job_end.strftime('%Y-%m-%d %H:%M:%S')
                        break
                else:
                    continue
                break

        if len(self.errors['sched_date_run_date']) <= 0:
            del self.errors['sched_date_run_date']
        else:
            self.errors['sched_date_run_date'] = list(self.errors['sched_date_run_date'].values())

    def validate(self):
        self.validate_schedule_period_in_measure_time()
        if self.schedule_data.data['type'] == 'date' and self.schedule_data.data['run_date'] is not None:
            self.validate_exact_date_overlap()
        if self.schedule_data.data['type'] == 'interval':
            self.validate_periodical_overlap()

        return self.errors.__len__() <= 0

    @staticmethod
    def run_job(schedule_id, measure_name, measure_data, run_type):
        measure = app.kernel().service(measure_name)
        try:
            measure.config_equipment(config=measure_data)
            schedule_db = Schedule.query.get(int(schedule_id))
            schedule_db.measures.append(measure.measure)
            db_session.commit()

            measure.do_measure()
        except MeasureException as e:
            if run_type == Schedule.RUN_TYPE_IMMEDIATE:
                raise e
            else:
                # TODO log exception
                print(e)
            pass
