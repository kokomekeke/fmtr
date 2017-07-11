import datetime
from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.field_strength_esmb import MeasureFieldStrengthESMB
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.field_strength_esmb',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_esmb/create")
def create_get():
    measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB
    sched_form = SchedulerForm()

    if measure.is_working:
        esmb_form = FieldStrengthESMBForm(**measure.config)
    else:
        esmb_form = FieldStrengthESMBForm()

    return render_template("measurements/field_strength_esmb/index.html",
                           sched_form=sched_form,
                           esmb_form=esmb_form,
                           measure=measure
                           )


@blueprint.route("/measurements/field_strength_esmb/validate", methods=['POST'])
def validate():
    form = FieldStrengthESMBForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/field_strength_esmb/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthESMBForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB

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


@blueprint.route("/measurements/field_strength_esmb/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = FieldStrengthESMBForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(chart_form.data['interval'] + 5)
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
