from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.occupancy_hp import OccupancyHPForm
from app.measurements.occupancy_hp import MeasureOccupancyHP
from app.forms.scheduler_form import SchedulerForm
from app.scheduler import Scheduler
import datetime


blueprint = Blueprint(
    'measurements.occupancy_hp',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/occupancy_hp")
def index():
    measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP
    sched_form = SchedulerForm()

    if measure.is_working:
        form = OccupancyHPForm(**measure.config)
    else:
        form = OccupancyHPForm()

    return render_template("measurements/occupancy_hp/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/occupancy_hp/validate", methods=['POST'])
def validate():
    form = OccupancyHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/occupancy_hp/start_stream", methods=['POST'])
def start_stream():
    form = OccupancyHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(form.data['interval'] + 5)
    scheduler.set_measure_data(form)
    scheduler.set_immediate_run_type()
    sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    # try:
    #     # print(form.data)
    #     measure.config_equipment(config=form.data)
    #     measure.do_measure()
    # except MeasureException as e:
    #     return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


@blueprint.route("/measurements/occupancy_hp/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = OccupancyHPForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(chart_form.data['interval'] + 5)
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
