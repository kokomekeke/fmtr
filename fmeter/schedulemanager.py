import fmeter
import jsonpickle
import datetime
import pytz

from datetime import timedelta

from apscheduler.jobstores.base import JobLookupError
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.schedulers.background import BackgroundScheduler
from flask_login import current_user

from fmeter.models import (
    Schedule,
    db_session,
    Measure,
    Equipment
)

kernel = fmeter.get_kernel()


class ScheduleManager:
    """
    Scheduler is responsible for interfacing with the APScheduler ( self.bg_scheduler )
    """
    measure = None
    measure_configuration = None
    measure_time = 0
    que_id = None
    schedule_data = None
    bg_scheduler = None
    errors = None
    run_type = Schedule.RUN_TYPE_SCHEDULED

    def __init__(self) -> None:
        self.errors = dict()

        # Load service instances
        self.bg_scheduler = kernel.service('scheduler')  # type: BackgroundScheduler
        self.logger = kernel.app.logger

        self.logger.debug("Scheduler instance created")

    def set_immediate_run_type(self):
        self.logger.debug("setting immadete run type")
        self.run_type = Schedule.RUN_TYPE_IMMEDIATE

    def set_measure(self, measure: Measure):
        self.logger.debug("setting measure")
        self.measure_configuration = measure.configuration
        self.measure = measure

    def set_measure_time(self, measure_time):
        self.logger.debug("setting measure time")
        self.measure_time = measure_time

    def set_schedule_data(self, schedule_data):
        self.logger.debug("setting schedule data")
        self.schedule_data = schedule_data

    def schedule(self):
        """
        Schedule a new measurement job.
        """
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

        kernel.socketio.send(dict(change=True))
        self._make_job_from_schedule_and_queue(schedule_db=schedule_db)

    def reschedule(self, schedule_id):
        """
        Reschedule an existing measurement job.
        It modifies only the job's trigger and the Schedule model.
        :param schedule_id:
        """
        try:
            schedule_entity = db_session.query(Schedule).get(int(schedule_id))
            self.__configure_sched_model_common(schedule_entity)
            db_session.commit()

            trigger = self.get_trigger(schedule_entity.start_date, schedule_entity.end_date)

            if schedule_entity.start_date < datetime.datetime.now():
                self.bg_scheduler.reschedule_job(schedule_entity.id, trigger)

        except JobLookupError as e:
            self.logger.warning(f"Schedule[{schedule_id}] not executed yet: {str(e)}")

    def get_trigger(self, start_date, end_date=None):
        """
        Trigger factory function
        :param start_date:
        :param end_date:
        :return: the generated trigger
        """
        trigger = None

        if self.schedule_data['type'] == 'interval':
            """
            Interval trigger
            """

            args = {
                'start_date': start_date,
                'end_date': end_date,
                self.schedule_data['period_unit']: self.schedule_data['period_value']
            }
            self.logger.warning(f"Interval trigger generated: {args}")
            trigger = IntervalTrigger(**args)
        elif self.schedule_data['type'] == Schedule.TYPE_INFINITE:
            """
            Infinite trigger
            """

            args = {
                'start_date': start_date,
                self.schedule_data['period_unit']: self.schedule_data['period_value']
            }
            self.logger.warning(f"Infinite trigger generated: {args}")
            trigger = IntervalTrigger(**args)

        elif self.schedule_data['type'] == 'date':
            """
            Date trigger
            """

            args = dict(
                run_date=start_date
            )

            self.logger.warning(f"Date trigger generated: {args}")
            trigger = DateTrigger(**args)

        return trigger

    def _make_job_from_schedule_and_queue(self, schedule_db):
        print("MEASCONFIG:", self.measure_configuration)
        job_parameters = dict(
            schedule_id=schedule_db.id,
            equipment_name=self.measure.equipment.slug,
            measure_name=self.measure.name,
            measure_data=self.measure_configuration,
            run_type=self.run_type
        )

        if self.run_type == Schedule.RUN_TYPE_SCHEDULED:

            trigger = self.get_trigger(
                schedule_db.start_date,
                schedule_db.end_date)

            job = self.bg_scheduler.add_job(
                self.insert_into_queue_handler,
                coalesce=True,
                trigger=trigger,
                id=str(schedule_db.id),
                kwargs=job_parameters
            )

            schedule_db.job_id = job.id
            db_session.commit()

        else:  # Immediate schedule goes directly into QueueHandler
            self.insert_into_queue_handler(**job_parameters)

    def validate_schedule_period_in_measure_time(self):
        self.logger.debug("Schdeuler: validating schedule period")
        if self.schedule_data['type'] == 'interval':
            delta = {
                self.schedule_data['period_unit']: float(self.schedule_data['period_value'])
            }
            if self.measure_time > timedelta(**delta).total_seconds():
                self.errors['sched_interval_period_value'] = [
                    'Period can\'t be shorter than measurement runtime. Measure time will be at least ' +
                    str(self.measure_time) + ' seconds.']

    def validate_exact_date_overlap(self):
        self.logger.info("Schdeuler: validating exact date overlap")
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

                if any([
                    current_job_start <= run_start <= current_job_end,
                    current_job_start <= run_end <= current_job_end
                ]):
                    pass
                    # TODO: Kell ez a feature?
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
        fmeter.get_kernel().app.logger.debug("getting periodical run times")

        run_times = []
        next_run_time = start_date

        while next_run_time and next_run_time <= end_date:
            run_times.append(next_run_time)
            next_run_time = trigger.get_next_fire_time(next_run_time, end_date)

        return run_times

    def validate_periodical_overlap(self):
        self.logger.info("validating periodical overlaps")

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
            # FIXME: refactor and fast overlap check
            # self.validate_schedule_period_in_measure_time()
            # self.validate_periodical_overlap()
            pass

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
    def insert_into_queue_handler(
            schedule_id,
            equipment_name,
            measure_name,
            measure_data,
            run_type,
            *args
    ):
        """
        APScheduler job belépési pont.
        A DB session a job végén minden esetben lezáródik.
        """
        kernel = fmeter.get_kernel()
        app = kernel.app

        with app.app_context():
            try:
                if len(args) == 6:
                    kernel.app.logger.error(
                        "Magic sixth args in queue_job(): %s",
                        args[5]
                    )

                equipment = (
                    db_session.query(Equipment)
                        .filter(Equipment.slug == equipment_name)
                        .one_or_none()
                )

                if equipment is None:
                    raise LookupError(
                        "Equipment not found: {}".format(equipment_name)
                    )

                que_id = str(equipment.que_id)

            except BaseException:
                db_session.rollback()
                raise

            finally:
                # A DbHandler saját sessionkezelőjének lezárása.
                kernel.service('db_session').close_session()

        kernel.app.logger.warning(
            "Inserting into Queue[%s] job of Schedule[%s]",
            que_id,
            schedule_id
        )

        kernel.service("queue_handler_{}".format(que_id)).add_job(
            schedule_id=schedule_id,
            measure_name=measure_name,
            measure_data=measure_data,
            run_type=run_type,
            eq_name=equipment_name
        )

    def resume(self, id: int):
        schedule = db_session.query(Schedule).get(id)
        self.bg_scheduler.resume_job(schedule.job_id)
        schedule.status = True
        db_session.commit()

    def pause(self, id: int):
        schedule = db_session.query(Schedule).get(id)
        self.bg_scheduler.pause_job(schedule.job_id)
        schedule.status = False
        db_session.commit()