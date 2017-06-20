from flask import render_template, Blueprint, jsonify, request
import app
from app.exceptions import *
from app.forms.narda import NardaForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.narda import MeasureNarda
import jsonpickle
from app.models import Schedule, db
import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.cron import CronTrigger

blueprint = Blueprint(
    'measurements.narda',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/narda")
def index():
    measure = app.kernel().service('narda')  # type: MeasureNarda
    sched_form = SchedulerForm()

    if measure.is_working:
        form = NardaForm(**measure.config)
    else:
        form = NardaForm()

    return render_template("measurements/narda/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/narda/validate", methods=['POST'])
def validate():
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/narda/start_stream", methods=['POST'])
def start_stream():
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('narda')  # type: MeasureNarda

    try:
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return ''

def schedule_start(config):
    measure = app.kernel().service('narda')  # type: MeasureNarda

    try:
        measure.config_equipment(config=config)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})


@blueprint.route("/measurements/narda/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('narda')  # type: MeasureNarda
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    measure_data = jsonpickle.decode(request.form['measure_data'])

    schedule_db = Schedule()
    schedule_db.start_date = sched_form.start_date.data if sched_form.data['type'] == 'interval' else sched_form.run_date.data
    schedule_db.end_date = sched_form.end_date.data
    schedule_db.equipment_id = measure.equipment_db.id
    schedule_db.measure_time = measure_data['interval']
    schedule_db.created_at = datetime.datetime.now()
    schedule_db.status = True
    schedule_db.measure_metadata = request.form['measure_data']
    schedule_db.trigger_metadata = jsonpickle.encode(sched_form.data)
    schedule_db.type = sched_form.data['type']

    db.session.add(schedule_db)
    db.session.commit()
    db.session.refresh(schedule_db)

    trigger = None
    if sched_form.data['type'] == 'interval':
        args = {'start_date': schedule_db.start_date,
                'end_date': schedule_db.end_date,
                sched_form.data['period_unit']: sched_form.data['period']}
        trigger = IntervalTrigger(**args)

    elif sched_form.data['type'] == 'date':
        args = {'run_date': schedule_db.start_date}
        trigger = DateTrigger(**args)

    scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
    job = scheduler.add_job(schedule_start, coalesce=True, trigger=trigger, id=str(schedule_db.id), args=[measure_data])

    schedule_db.job_id = job.id
    db.session.commit()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
