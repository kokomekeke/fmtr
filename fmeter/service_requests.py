import fmeter
from datetime import datetime

from .models import (
    EventLog
)
from .models import db_session
from .selectors import get_schedules_by_queue_id

kernel = fmeter.get_kernel()


def new_event_log(
    message: str = "No message",
    timestamp: datetime = None,
    type=0,
    measure_id=None,
    equipment_id=None
):
    """
    Creates a new event log
    :param message: Message to be used
    :param timestamp:
    :param type:
    :param measure_id:
    :param equipment_id:
    :return:
    """
    with db_session.context() as session:
        new_log = EventLog()

        new_log.timestamp = timestamp if timestamp else datetime.now()
        new_log.message = str(message)

        new_log.type = type

        if measure_id:
            new_log.measure_id = measure_id

        if equipment_id:
            new_log.equipment_id = equipment_id

        # Store new EventLog record to DataBase
        session.add(new_log)
        session.commit()


def toggle_automatic_jobs_in_queue(queue_id: int, cmd: str = 'resume'):
    """
    Enables/Disables all automatic job runs in a queue
    :param queue_id: id of any queue
    :param cmd:
    :return:
    """
    scheduler = kernel.service('scheduler')  # type: BackgroundScheduler
    queue_handler = kernel.service(f"queue_handler_{queue_id}")  # type: QueueHandler

    schedules = get_schedules_by_queue_id(queue_id=queue_id)
    for schedule in schedules:
        if cmd == 'resume':
            scheduler.resume_job(job_id=schedule.job.id)
            kernel.app.logger.warning(f"Job[{ schedule.job.id }] resumed")

        elif cmd == 'pause':
            scheduler.pause_job(job_id=schedule.job.id)
            kernel.app.logger.warning(f"Job[{ schedule.job.id }] paused")

    # Toggle the flag in the QueueHandler
    queue_handler.automatic_jobs = True if cmd == 'resume' else False

    return queue_handler.automatic_jobs


def get_service_state(service_slug):
    """
    :param service_slug: slug that identifies service instance
    :return: dict of current state of service or None
    """
    return kernel.service(service_slug).state if kernel.is_service_enabled(service_slug) else None
