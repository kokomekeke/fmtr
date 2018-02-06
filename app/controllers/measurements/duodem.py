from datetime import datetime
from flask import render_template, Blueprint, jsonify, request, current_app, abort
import app
from app.exceptions import *
from app.forms.measurements.duodem import DuodemForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.duodem import MeasureDuodem
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.duodem',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/duodem/create")
def create_get():
    print("create get duodem")
    measure = app.kernel().service('duodem')  # type: MeasureDuodem
    sched_form = SchedulerForm()

    if measure.is_working:
        duodem_form = DuodemForm(**measure.config)
    else:
        duodem_form = DuodemForm()

    return render_template("measurements/duodem/index.html",
                           sched_form=sched_form,
                           duodem_form=duodem_form,
                           measure=measure
                           )


@blueprint.route("/measurements/duodem/validate", methods=['POST'])
def validate():
    print("validate duodem")
    form = DuodemForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/duodem", methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store duodem")
    form = DuodemForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure_service = app.kernel().service('duodem')  # type: MeasureDuodem

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id, form.data['interval'] + 5)
    current_app.logger.info("'Duodem' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'Duodem' measurement.")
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
            current_app.logger.info("'Duodem' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/duodem/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule duodem")
    measure_service = app.kernel().service('duodem')  # type: MeasureDuodem
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    meausure_form = DuodemForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(meausure_form.data['name'], meausure_form.data, measure_service.equipment_db.id, meausure_form.data['interval'] + 5)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
