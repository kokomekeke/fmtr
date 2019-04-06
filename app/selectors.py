from typing import List
from .models import db_session
from .models import Schedule
from .models import Equipment


def get_schedules_by_queue_id(queue_id: int) -> List[Schedule]:
    return db_session.query(Schedule).join(Schedule.job).join(Equipment).filter(
        Equipment.que_id == queue_id,
        Schedule.run_type == Schedule.RUN_TYPE_SCHEDULED
    ).all()
