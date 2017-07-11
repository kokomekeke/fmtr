import datetime
from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.measurements.field_strength_hp import FieldStrengthHPForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.field_strength_hp import MeasureFieldStrengthHP
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.field_strength_hp',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_hp/create")
def create_get():
    measure = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP
    sched_form = SchedulerForm()

    if measure.is_working:
        form = FieldStrengthHPForm(**measure.config)
    else:
        form = FieldStrengthHPForm()

    return render_template("measurements/field_strength_hp/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/field_strength_hp/validate", methods=['POST'])
def validate():
    form = FieldStrengthHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/field_strength_hp/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(form.data['interval'] + 5)
    scheduler.set_measure_data(form)
    scheduler.set_immediate_run_type()
    sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    scheduler.set_schedule_data(sched_form)

    # csak schedulált mérésnél kell vizsgálni az átfedéseket, a manuális egyből bekerül a process queueba
    # if not scheduler.validate():
    #     return jsonify({"errors": scheduler.errors})

    try:
        scheduler.schedule()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


@blueprint.route("/measurements/field_strength_hp/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = FieldStrengthHPForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(chart_form.data['interval'] + 5)
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
