from flask import render_template, Blueprint, request, flash, redirect, url_for
from app.models import db, Schedule, ScheduledJob, db_session
from apscheduler.schedulers.background import BackgroundScheduler
from app.utils import redirect_url
import datetime
import app
from app.forms.scheduler_form import SchedulerForm
import jsonpickle


blueprint = Blueprint(
    'schedule',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/schedule", methods=['GET'])
def index():
    schedules = Schedule.query.outerjoin(Schedule.job).order_by(ScheduledJob.next_run_time.desc()).all()

    return render_template('schedules/index.html', schedules=schedules, now=datetime.datetime.now())


@blueprint.route("/schedule/<int:id>/status", methods=['POST'])
def status(id):
    schedule = Schedule.query.get(id)
    scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
    if int(request.form['status']) == 1:
        schedule.status = True
        scheduler.resume_job(schedule.job_id)
    else:
        schedule.status = False
        scheduler.pause_job(schedule.job_id)

    db_session.commit()

    flash('Schedule have been updated.', 'success')

    return redirect(redirect_url())


@blueprint.route("/schedule/<int:id>", methods=['GET'])
def show(id):
    schedule = Schedule.query.get(id)

    if not schedule:
        return redirect(url_for('schedule.index'))

    sched_form = SchedulerForm(obj=schedule)

    measure_form_factory = app.kernel().service(schedule.equipment.slug + '_form_factory')
    measure_form = measure_form_factory.create_form(jsonpickle.decode(schedule.measure_metadata))

    return render_template('schedules/view.html', schedule=schedule, sched_form=sched_form, measure_form=measure_form, now=datetime.datetime.now())


@blueprint.route("/schedule/<int:id>", methods=['DELETE'])
def delete(id):
    schedule = Schedule.query.get(id)

    scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
    scheduler.remove_job(schedule.job_id)

    db_session.delete(schedule)
    db_session.commit()

    flash('Schedule was deleted successfully', 'success')

    return redirect(redirect_url())
