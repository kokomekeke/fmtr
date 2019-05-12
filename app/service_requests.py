import app
from .selectors import get_schedules_by_queue_id

kernel = app.kernel()  # type: Kernel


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
