import datetime
from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.measurements.narda import NardaForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.narda import MeasureNarda
from app.models import Measure
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.narda',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/narda/create")
def create_get():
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

    measure_service = app.kernel().service('narda')  # type: MeasureNarda

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id)

    print(measure)
    print(measure.config)

    # scheduler = Scheduler()
    # scheduler.set_measure(measure)
    # scheduler.set_measure_time(form .data['interval'] + 5)
    # scheduler.set_measure_data(form)
    # scheduler.set_immediate_run_type()
    # sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    # scheduler.set_schedule_data(sched_form)

    # csak schedulált mérésnél kell vizsgálni az átfedéseket, a manuális egyből bekerül a process queueba
    # if not scheduler.validate():
    #     return jsonify({"errors": scheduler.errors})

    # try:
    #     scheduler.schedule()
    # except MeasureException as e:
    #     return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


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
