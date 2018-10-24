from datetime import datetime
from flask import render_template, Blueprint, jsonify, request,current_app,redirect,flash
import app
from app.exceptions import *
from app.forms.measurements.gps_request import GPSRequestForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.gps_request import MeasureServiceGPSRequest
from app.scheduler import Scheduler
from app.utils import redirect_url
from app.models import Measure
import jsonpickle
blueprint = Blueprint(
    'measurements.gps_request',
    __name__,
    template_folder='../../templates'
)

@blueprint.route("/measurements/narda/edit/<int:measure_id>", methods=['GET', 'POST'])
def edit(measure_id):
    cur_measure_id = app.kernel().service('narda').measure.id
    if measure_id is cur_measure_id:
        flash("Nem szerkeszthető olyan mérés ami fut")
        return redirect(redirect_url('measurements.narda'))
    measure = db_session.query(Measure).get(measure_id)
    measure_obj = MeasureFactory.create(measure.name,jsonpickle.decode(measure.config),measure.equipment_id,measure.run_time)



    sched_form = SchedulerForm()
    form = GPSRequestForm(**jsonpickle.decode(measure.config))

    edit_switch = True
    return render_template("measurements/narda/edit.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure,
                           isEdit=edit_switch
                           )
@blueprint.route("/measurements/narda/store_edit/<int:id>", methods=['POST'])
def store_edit(id):
    print("store narda in edit")
    form = GPSRequestForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service('gps_request')
    measure = db_session.query(Measure).get(id)
    if request.form['action'] == 'start2' or request.form['action'] == 'save2':
        measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id, form.data['interval'] + 15,id=id)

    if request.form['action'] == 'start2':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        scheduler = Scheduler()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data({'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'%Y-%m-%d %H:%M:%S'), 'type': 'date'})


        try:
            scheduler.schedule()
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})

@blueprint.route("/measurements/gps_request/create")
def create_get():
    print("create get gps")
    measure = app.kernel().service('gps_request')  # type: MeasureServiceGPSRequest
    sched_form = SchedulerForm()

    if measure.is_working:
        gps_form = GPSRequestForm(**measure.config)
    else:
        gps_form = GPSRequestForm()

    return render_template("measurements/gps_request/index.html",
                           sched_form=sched_form,
                           gps_form=gps_form,
                           measure=measure
                           )


@blueprint.route("/measurements/gps_request/validate", methods=['POST'])
def validate():
    print("validate gps")
    form = GPSRequestForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/gps_request", methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store gps")
    form = GPSRequestForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure_service = app.kernel().service('gps_request')  # type: MeasureServiceGPSRequest

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id, form.data['interval'] + 5)

    current_app.logger.info("'GPS' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.warning("Current user no permission to run 'GPS' measurement.")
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
            current_app.logger.info("'GPS' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/gps_request/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule gps")
    measure_service = app.kernel().service('gps_request')  # type: MeasureServiceGPSRequest
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    meausure_form = GPSRequestForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(meausure_form.data['name'], meausure_form.data, measure_service.equipment_db.id, meausure_form.data['interval'] + 5)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
