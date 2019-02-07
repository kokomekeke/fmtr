from apscheduler.jobstores.base import JobLookupError
import datetime
from datetime import timedelta
import pytz
import jsonpickle
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
import app
from app.models import Schedule, db_session, Measure, Equipment
from flask_login import current_user

# TODO: ez az if-es belégetésnél pár fokkal jobb, de ezt is buntetni kellene


class Scheduler:
    measure = None
    measure_configuration = None
    measure_time = 0
    que_id = None
    schedule_data = None
    bg_scheduler = None
    errors = None
    run_type = Schedule.RUN_TYPE_SCHEDULED

    def __init__(self) -> None:
        app.kernel().app.logger.info("initing the scheduler")
        super().__init__()
        self.bg_scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
        self.errors = {}

    def set_immediate_run_type(self):
        app.kernel().app.logger.info("setting immadete run type")
        self.run_type = Schedule.RUN_TYPE_IMMEDIATE

    def set_measure(self, measure: Measure):
        app.kernel().app.logger.info("setting measure")
        self.measure_configuration = measure.configuration
        self.measure = measure

    def set_measure_time(self, measure_time):
        app.kernel().app.logger.info("setting measure time")
        self.measure_time = measure_time

    def set_schedule_data(self, schedule_data):
        app.kernel().app.logger.info("setting shcedule data")
        self.schedule_data = schedule_data

    def schedule(self):
        """Schedule a new measurement job."""
        schedule_db = Schedule()
        self.__configure_sched_model_common(schedule_db)
        schedule_db.measure_id = self.measure.id
        schedule_db.equipment_id = self.measure.equipment_id
        schedule_db.measure_time = self.measure_time
        schedule_db.run_type = self.run_type
        schedule_db.creator = current_user.id
        schedule_db.status = True
        db_session.add(schedule_db)
        db_session.commit()
        app.kernel().socketio.send({'change': True})

        self._make_job_from_schedule_and_queue(schedule_db=schedule_db)

    def reschedule(self, schedule_id):
        """Reschedule an existing measurement job.

        It modifies only the job's trigger and the Schedule model.
        """
        try:
            schedule_entity = db_session.query(Schedule).get(int(schedule_id))
            self.__configure_sched_model_common(schedule_entity)
            db_session.commit()

            trigger = self.get_trigger(schedule_entity.start_date, schedule_entity.end_date)

            if schedule_entity.start_date < datetime.datetime.now():
                self.bg_scheduler.reschedule_job(schedule_entity.id, trigger)

        except JobLookupError as e:
            app.kernel().app.logger.warning('Schedule[%s] not executed yet: %s' % (schedule_id, str(e)))

    def get_trigger(self, start_date, end_date=None):

        app.kernel().app.logger.info("getting triggers in scheduler calss")
        trigger = None
        if self.schedule_data['type'] == 'interval':
            args = {
                'start_date': start_date,
                'end_date': end_date,
                self.schedule_data['period_unit']: self.schedule_data['period_value']
            }
            app.kernel().app.logger.warning('Interval trigger generated: %s' % args)
            trigger = IntervalTrigger(**args)
        elif self.schedule_data['type'] == Schedule.TYPE_INFINITE:
            args = {
                'start_date': start_date,
                self.schedule_data['period_unit']: self.schedule_data['period_value']
            }
            app.kernel().app.logger.warning('Inifinite trigger generated: %s' % args)
            trigger = IntervalTrigger(**args)

        elif self.schedule_data['type'] == 'date':
            args = {'run_date': start_date}

            app.kernel().app.logger.warning('Date trigger generated: %s' % args)
            trigger = DateTrigger(**args)

        return trigger

    def _make_job_from_schedule_and_queue(self, schedule_db):

        if self.run_type == Schedule.RUN_TYPE_SCHEDULED:
            trigger = self.get_trigger(
                schedule_db.start_date,
                schedule_db.end_date)

            job = self.bg_scheduler.add_job(
                self.queue_job,
                coalesce=True,
                trigger=trigger,
                id=str(schedule_db.id),
                args=[
                    schedule_db.id,
                    self.measure.equipment.slug,
                    self.measure.name,
                    self.measure_configuration,
                    self.run_type,

                ]
            )
            schedule_db.job_id = job.id
            db_session.commit()
        else:
            self.queue_job(
                schedule_db.id,
                self.measure.equipment.slug,
                self.measure.name,
                self.measure_configuration,
                self.run_type,
            )

    def validate_schedule_period_in_measure_time(self):
        app.kernel().app.logger.info("validating schedule periond,in measure time")
        if self.schedule_data['type'] == 'interval':
            delta = {
                self.schedule_data['period_unit']: float(self.schedule_data['period_value'])
            }
            if self.measure_time > timedelta(**delta).total_seconds():
                self.errors['sched_interval_period_value'] = [
                    'Period can\'t be shorter than measurement runtime. Measure time will be at least ' +
                    str(self.measure_time) + ' seconds.']

    def validate_exact_date_overlap(self):
        app.kernel().app.logger.info("validatin if the exact dates overlap")
        # validating exact date schedule
        current_job_start = pytz.utc.localize(self.schedule_data['run_date'])
        current_job_end = current_job_start + timedelta(seconds=self.measure_time)

        equipment_schedules = db_session.query(Schedule).outerjoin(Schedule.job) \
            .filter(
            (Schedule.end_date >= current_job_start.strftime('%Y-%m-%d %H:%M:%S')) | (Schedule.end_date == None)) \
            .filter(Schedule.start_date <= current_job_end.strftime('%Y-%m-%d %H:%M:%S')) \
            .filter(Schedule.equipment_id == self.measure.equipment.id)

        equipment_schedules = equipment_schedules.all()

        self.errors['sched_date_run_date'] = []
        for schedule in equipment_schedules:
            job = self.bg_scheduler.get_job(schedule.job_id)
            if job is None:
                # ha nincs job és mégis beleesik a start-end datebe, akkor jelenleg fut
                run_start = schedule.start_date.replace(tzinfo=pytz.UTC)
                run_end = run_start + timedelta(seconds=schedule.measure_time)
                if (current_job_start <= run_start <= current_job_end) \
                        or (current_job_start <= run_end <= current_job_end):
                    pass
                    # self.errors['sched_date_run_date'].append('<b>Schedule overlap detected.</b> '
                    #                                           'Another measure is running from ' +
                    #                                           run_start.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                           ' till ' + run_end.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                           ' and current scheduled job should be running from ' +
                    #                                           current_job_start.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                           ' till ' + current_job_end.strftime('%Y-%m-%d %H:%M:%S'))
            else:
                runtimes = job._get_run_times(current_job_end)

                for run_start in runtimes:
                    run_start = run_start.replace(tzinfo=pytz.UTC)
                    run_end = run_start + timedelta(seconds=schedule.measure_time)
                    pass
                    # if (current_job_start <= run_start <= current_job_end) \
                    #         or (current_job_start <= run_end <= current_job_end):
                    #     self.errors['sched_date_run_date'].append('<b>Schedule overlap detected.</b> '
                    #                                               'Another measure will be running from ' +
                    #                                               run_start.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                               ' till ' + run_end.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                               ' and current scheduled job should be running from ' +
                    #                                               current_job_start.strftime('%Y-%m-%d %H:%M:%S') +
                    #                                               ' till ' + current_job_end.strftime(
                    #         '%Y-%m-%d %H:%M:%S'))

        if len(self.errors['sched_date_run_date']) <= 0:
            del self.errors['sched_date_run_date']

    def _get_periodical_run_times(self, start_date, end_date, trigger):
        app.kernel().app.logger.info("getting periodical run times")
        run_times = []
        next_run_time = start_date
        while next_run_time and next_run_time <= end_date:
            run_times.append(next_run_time)
            next_run_time = trigger.get_next_fire_time(next_run_time, end_date)

        return run_times

    def validate_periodical_overlap(self):
        app.kernel().app.logger.info("validating periodcal overlaps")
        # validating periodical schedule
        _start_date = self.schedule_data['start_date'].replace(tzinfo=pytz.UTC)
        _end_date = self.schedule_data['end_date'].replace(tzinfo=pytz.UTC)
        trigger = self.get_trigger(_start_date, _end_date)
        runtimes = self._get_periodical_run_times(_start_date, _end_date, trigger)

        self.errors['sched_date_run_date'] = {}
        for rt in runtimes:
            current_job_start = rt.replace(tzinfo=pytz.UTC)
            current_job_end = current_job_start + timedelta(seconds=self.measure_time)

            equipment_schedules = db_session.query(Schedule).join(Schedule.job) \
                .filter((Schedule.end_date >= current_job_start) | (Schedule.end_date == None)) \
                .filter(Schedule.start_date <= current_job_end) \
                .filter(Schedule.equipment_id == self.measure.equipment.id)

            equipment_schedules = equipment_schedules.all()

            for schedule in equipment_schedules:
                if schedule.id in self.errors['sched_date_run_date']:
                    break
                job = self.bg_scheduler.get_job(schedule.job_id)
                runtimes = job._get_run_times(current_job_end)

                for run_start in runtimes:
                    run_start = run_start.replace(tzinfo=pytz.UTC)
                    run_end = run_start + timedelta(seconds=schedule.measure_time)

                    if (current_job_start <= run_start <= current_job_end) \
                            or (current_job_start <= run_end <= current_job_end):
                        # self.errors['sched_date_run_date'][schedule.id] = \
                        #     '<b>Schedule overlap detected.</b> Another measure will be running from ' \
                        #     + run_start.strftime('%Y-%m-%d %H:%M:%S') + ' till ' \
                        #     + run_end.strftime('%Y-%m-%d %H:%M:%S') \
                        #     + ' and current scheduled job should be running from ' \
                        #     + current_job_start.strftime('%Y-%m-%d %H:%M:%S') + ' till ' \
                        #     + current_job_end.strftime('%Y-%m-%d %H:%M:%S')
                        break
                else:
                    continue
                break

        if len(self.errors['sched_date_run_date']) <= 0:
            del self.errors['sched_date_run_date']
        else:
            self.errors['sched_date_run_date'] = list(self.errors['sched_date_run_date'].values())

    def validate(self):
        if self.schedule_data['type'] == 'date' and self.schedule_data['run_date'] is not None:
            self.validate_exact_date_overlap()
        if self.schedule_data['type'] == 'interval':
            self.validate_schedule_period_in_measure_time()
            self.validate_periodical_overlap()

        return self.errors.__len__() <= 0

    def __configure_sched_model_common(self, schedule):
        if self.schedule_data['type'] == 'interval':
            schedule.start_date = self.schedule_data['start_date']  # .replace(tzinfo=pytz.UTC)
            schedule.end_date = self.schedule_data['end_date']  # .replace(tzinfo=pytz.UTC)
        elif self.schedule_data['type'] == Schedule.TYPE_INFINITE:
            schedule.start_date = self.schedule_data['start_date']  # .replace(tzinfo=pytz.UTC)
        else:
            schedule.start_date = self.schedule_data['run_date']  # .replace(tzinfo=pytz.UTC)
            schedule.end_date = self.schedule_data['run_date'] + timedelta(
                seconds=self.measure_time)  # .replace(tzinfo=pytz.UTC)
        schedule.created_at = datetime.datetime.now()  # .replace(tzinfo=pytz.UTC)
        schedule.trigger_metadata = jsonpickle.encode(self.schedule_data)
        schedule.type = self.schedule_data['type']

    @staticmethod
    def queue_job(*args):
        app.kernel().app.logger.warning('QUE job with sch id:'+str(args[0]))
        # TODO get the names from kwargs
        schedule_id = args[0]
        eq_name = args[1]
        measure_data = args[3]
        run_type = args[4]
        measure_name = args[2]

        with app.kernel().app.app_context():
            equipment = db_session.query(Equipment).filter(Equipment.slug == eq_name).first()
            que_id = str(equipment.que_id)
            #que_id='11' #TODO not

        app.kernel().app.logger.info(
            "Scheduler queueing job for schedule[%s], measure '%s' on equipment '%s' with que id '%s'" % (
                schedule_id,
                measure_name,
                eq_name,
                que_id
            ))
        print('curr queue id:'+str(que_id)+'eq name :'+str(eq_name))
        queue_handler = app.kernel().service('queue_handler_' + str(que_id))  # type: QueueHandler

        queue_handler.add_job(
            schedule_id=schedule_id,
            measure_name=measure_name,
            measure_data=measure_data,
            run_type=run_type,
            eq_name=eq_name
        )

    def dequeue_job(self, schedule_id):
        app.kernel().app.logger.warning('DEQUE job with sch id:'+str(schedule_id))
        schedule_db = db_session.query(Schedule).get(int(schedule_id))  # type: Schedule
        # TODO: Valami módon elérni, hogy késleltetve legyen megismételve az adatbázis query, hogy ne legyen NoneType vagy a felhasználónak valami barátit visszajelezni
        if (schedule_db is None): # Amikor gyorsan nyomjuk a gombot és nincs benne még a db-ben akkor NoneType error elkerülésére
            return
        measure_name = schedule_db.measure.name
        eq_name = schedule_db.equipment.slug
        equipment = db_session.query(Equipment).filter(Equipment.slug == eq_name).first()

        que_id = str(equipment.que_id)

        print('deque job with;'+str(que_id))

        app.kernel().app.logger.info(
            'Dequeue job[%s][%s] from %s with que_id %s' % (measure_name, schedule_id, eq_name, que_id))

        queue_handler = app.kernel().service('queue_handler_' + str(que_id))  # type: QueueHandler
        queue_handler.remove_job(schedule_id=schedule_db.id)
