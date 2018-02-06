from datetime import datetime
from flask import render_template, Blueprint, jsonify, request, abort, current_app
import app
from app.exceptions import *
from app.forms.measurements.sat_tandberg import SATTandbergForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.sat_tandberg import MeasureSATTandberg
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.sat_tandberg',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/sat_tandberg/create")
def create_get():
    print("create get sat")
    measure = app.kernel().service('sat_tandberg')  # type: MeasureSATTandberg
    sched_form = SchedulerForm()

    if measure.is_working:
        tandberg_form = SATTandbergForm(**measure.config)
    else:
        tandberg_form = SATTandbergForm()

    return render_template("measurements/sat_tandberg/index.html",
                           sched_form=sched_form,
                           tandberg_form=tandberg_form,
                           measure=measure
                           )


@blueprint.route("/measurements/sat_tandberg/validate", methods=['POST'])
def validate():
    print("validate sat")
    form = SATTandbergForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/sat_tandberg", methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store sat")
    form = SATTandbergForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure_service = app.kernel().service('sat_tandberg')  # type: MeasureSATTandberg

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id, form.data['interval'] + 5)

    current_app.logger.info("'Sat Tandberg' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'Sat Tandberg' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        scheduler = Scheduler()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data({'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'%Y-%m-%d %H:%M:%S'), 'type': 'date'})

        try:
            scheduler.schedule()
            current_app.logger.info("'Sat Tandberg' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/sat_tandberg/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule sat")
    measure_service = app.kernel().service('sat_tandberg')  # type: MeasureSATTandberg
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    meausure_form = SATTandbergForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(meausure_form.data['name'], meausure_form.data, measure_service.equipment_db.id, meausure_form.data['interval'] + 5)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
