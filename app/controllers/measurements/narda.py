print('IMPORT APP.CONTROLLERS.MEASUREMENTS.NARDA')

from datetime import datetime
import jsonpickle
from flask import render_template
from flask import Blueprint
from flask import jsonify
from flask import request
from flask import current_app
from flask import redirect
from flask import flash
from flask import abort
import app
from app.exceptions import *
from app.forms.measurements.narda import NardaForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.narda import MeasureServiceNarda
from app.models import db_session, Measure
from app.scheduler import Scheduler
import logging
MEASUREMENT_SLUG = 'narda'
blueprint = Blueprint(
    'measurements.' + MEASUREMENT_SLUG,
    __name__,
    template_folder='../../templates'
)

@blueprint.route("/measurements/narda/schedule2/<int:id>", methods=['POST'])
def schedule2(id):

    measure = db_session.query(Measure).get(id)
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    form = NardaForm(prefix='chart_data_')
    measure = MeasureFactory.edit_and_save(measure.name, form.data, measure.equipment_id,
                                             form.data['interval'] + 15, id=id)


    scheduler = Scheduler()
    scheduler.set_measure(measure)
    #scheduler.get_schedule(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/edit/<int:measure_id>", methods=['GET', 'POST'])
def edit(measure_id):
    if app.kernel().service(MEASUREMENT_SLUG).get_is_working():
        cur_measure_id = app.kernel().service(MEASUREMENT_SLUG).measure.id
        if measure_id is cur_measure_id:
            flash("Nem szerkeszthető olyan mérés ami fut")
            return redirect('measurements.' + MEASUREMENT_SLUG)
    measure = db_session.query(Measure).get(measure_id)
    measure_obj = MeasureFactory.create(
        measure.name,
        jsonpickle.decode(measure.config),
        measure.equipment_id,
        measure.run_time)

    sched_form = SchedulerForm()
    form = NardaForm(**jsonpickle.decode(measure.config))

    edit_switch = True
    return render_template(
        "measurements/" + MEASUREMENT_SLUG + "/edit.html",
        sched_form=sched_form,
        form=form,
        measure=measure,
        isEdit=edit_switch
    )
@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/store_edit/<int:id>", methods=['POST'])
def store_edit(id):
    current_app.logger.info("%s store-edit" % MEASUREMENT_SLUG)
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceNarda
    measure = db_session.query(Measure).get(id)
    if request.form['action'] == 'start2' or request.form['action'] == 'save2':
        measure = MeasureFactory.create_and_save(
            form.data['name'],
            form.data,
            measure_service.equipment_db.id,
            form.data['interval'] + 15,
            id=id)

    if request.form['action'] == 'start2':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        scheduler = Scheduler()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data(
            {
                'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
                'type': 'date'
            })

        try:
            scheduler.schedule()
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/create")
def create_get():
    print("create get occupancy hp")
    measure = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceNarda
    sched_form = SchedulerForm()

    if measure.is_working:
        form = NardaForm(**measure.config)
    else:
        form = NardaForm()

    return render_template(
        "measurements/" + MEASUREMENT_SLUG + "/index.html",
        sched_form=sched_form,
        form=form,
        measure=measure
    )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate occupancy hp")
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})



@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store occupancy hp")
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceNarda

    measure = MeasureFactory.create_and_save(
        form.data['name'],
        form.data,
        measure_service.equipment_db.id,
        form.data['interval'] + 15)

    current_app.logger.info("'Occupany HP' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'Occupany HP' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        scheduler = Scheduler()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        try:
            scheduler.schedule()
            current_app.logger.info("'Occupany HP' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})
    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule occupancy hp")
    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceNarda
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    measure_form = NardaForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(
        measure_form.data['name'],
        measure_form.data,
        measure_service.equipment_db.id,
        measure_form.data['interval'] + 15)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})

