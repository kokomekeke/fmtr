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


def get_service_state(service_slug: str) -> dict:
    """
    :param service_slug: slug that identifies service instance
    :return: dict of current state of service or None
    """
    return kernel.service(service_slug).state if kernel.is_service_enabled(service_slug) else None
