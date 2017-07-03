from flask import render_template, Blueprint, request, flash, redirect, url_for, Response
from app.models import db, Schedule, ScheduledJob, db_session, Measure, MeasureResult
from sqlalchemy import func, desc
from apscheduler.schedulers.background import BackgroundScheduler
from app.utils import redirect_url
import datetime
import app
from app.pagination import Pagination
from app.forms.scheduler_form import SchedulerForm
import jsonpickle
import json

PER_PAGE = 2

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


@blueprint.route("/measure-details/<int:id>", defaults={'page': 1}, methods=['GET'])
@blueprint.route("/measure-details/<int:id>/page/<int:page>", methods=['GET'])
def detail(id, page):
    global PER_PAGE

    measure_data = db_session.query(Measure, Schedule) \
        .join(Measure.schedule) \
        .join(Schedule) \
        .filter(Measure.id == id).first()

    measure = measure_data[0]
    schedule = measure_data[1]

    measure_form_factory = app.kernel().service(schedule.equipment.slug + '_form_factory')
    measure_form = measure_form_factory.create_form(jsonpickle.decode(schedule.measure_metadata))

    sched_form = SchedulerForm(obj=measure_data[1])

    total_count = db_session.query(func.count(MeasureResult.id)).filter(MeasureResult.measure_id == id).scalar()
    pagination = Pagination(total_count, page, PER_PAGE)
    if pagination.is_valid:
        offset = (page - 1) * PER_PAGE
        measure_query = db_session.query(MeasureResult) \
            .filter(MeasureResult.measure_id == id) \
            .order_by(desc(MeasureResult.created_at)) \
            .limit(PER_PAGE).offset(offset)

        measure_results = measure_query.all()
    else:
        measure_results = None

    return render_template(
        'schedules/detail.html',
        schedule=schedule,
        sched_form=sched_form,
        measure=measure,
        measure_form=measure_form,
        measure_results=measure_results,
        pagination=pagination
    )


@blueprint.route("/measure-export/<int:id>", methods=['POST'])
def export(id):
    export_ids = request.form.getlist('export')

    measure_data = db_session.query(Measure, Schedule) \
        .join(Measure.schedule) \
        .join(Schedule) \
        .filter(Measure.id == int(id)).all()[0]

    if len(export_ids) == 0:
        measure_results = db_session.query(MeasureResult) \
            .filter(MeasureResult.measure_id == int(id)).all()
    else:
        measure_results = db_session.query(MeasureResult) \
            .filter(MeasureResult.measure_id == int(id), MeasureResult.id.in_(export_ids)).all()

    csv = ""
    for result in measure_results:
        csv += str(result.created_at) + "\t"
        result.results = result.results.replace('\'', '"')
        csv += str(json.loads(result.results)['result']) + "\n"

    return Response(csv, mimetype='text/plain')
