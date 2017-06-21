from flask import render_template, Blueprint, jsonify, request
import app
from app.exceptions import *
from app.forms.narda import NardaForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.narda import MeasureNarda
from app.models import Antenna, db
import jsonpickle
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.narda',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/narda")
def index():
    measure = app.kernel().service('narda')  # type: MeasureNarda
    sched_form = SchedulerForm()

    if measure.get_is_working():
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


@blueprint.route("/measurements/narda/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('narda')  # type: MeasureNarda
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = NardaForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(chart_form.data['interval'] + 5)
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
