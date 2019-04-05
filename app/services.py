import app
from .selectors import get_schedules_by_queue_id

kernel = app.kernel()  # type Kernel


def toggle_automatic_jobs_in_queue(queue_id: int, cmd: str):
    """
    Enables/Disables all automatic job runs in a queue
    :param queue_id: id of any queue
    :param cmd: enable if true else disable schedules
    :return:
    """
    scheduler = kernel.service('scheduler')  # type: BackgroundScheduler
    schedules = get_schedules_by_queue_id(queue_id=queue_id)

    for schedule in schedules:
        if cmd == 'resume':

            scheduler.resume_job(job_id=schedule.job.id)
            kernel.app.logger.warning('Job[%s] resumed' % schedule.job.id)

        elif cmd == 'pause':

            scheduler.pause_job(job_id=schedule.job.id)
            kernel.app.logger.warning('Job[%s] paused' % schedule.job.id)

        else:

            kernel.app.logger.error('CMD is unknown')
            raise Exception('CMD is unknown')

