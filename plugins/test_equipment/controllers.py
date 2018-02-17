from datetime import datetime
from flask import render_template
from flask import jsonify
from flask import request
from flask import current_app
from flask import redirect
from flask import flash
from flask import abort
import app
from app.exceptions import MeasureException
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from plugins.test_equipment import MEASUREMENT_SLUG, blueprint
from plugins.test_equipment.forms import TestEquipmentForm
from app.scheduler import Scheduler
from app.models import Measure
from app.utils import redirect_url
import jsonpickle




@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule2/<int:id>", methods=['POST'])
def schedule2(id):
    measure = Measure.query.get(id)
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    form = TestEquipmentForm(prefix='chart_data_')
    measure = MeasureFactory.edit_and_save(measure.name, form.data, measure.equipment_id,
                                           form.data['interval'] + 15, id=id)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    # scheduler.get_schedule(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/edit/<int:measure_id>", methods=['GET', 'POST'])
def edit(measure_id):
    if app.kernel().service('narda').measure is not None:
        cur_measure_id = app.kernel().service('narda').measure.id
        if measure_id is cur_measure_id:
            flash("Nem szerkeszthető olyan mérés ami fut")
            return redirect(redirect_url('plugins.' + MEASUREMENT_SLUG))
    measure = Measure.query.get(measure_id)
    sched_form = SchedulerForm()
    form = TestEquipmentForm(**jsonpickle.decode(measure.config))

    edit_switch = True
    return render_template("measurements/" + MEASUREMENT_SLUG + "/edit.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure,
                           isEdit=edit_switch
                           )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/store_edit/<int:id>", methods=['POST'])
def store_edit(id):
    form = TestEquipmentForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureNarda
    measure = Measure.query.get(id)

    measure = MeasureFactory.edit_and_save(measure.name, form.data, measure_service.equipment_db.id,
                                           form.data['interval'] + 15, id=id)

    if request.form['action'] == 'start2':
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
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/create")
def create_get():
    print("create get narda")
    measure = app.kernel().service('narda')  # type: MeasureNarda
    print(measure)

    sched_form = SchedulerForm()
    if measure.is_working:
        form = TestEquipmentForm(**measure.config)
    else:
        form = TestEquipmentForm()
    return render_template("measurements/narda/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate narda")
    form = TestEquipmentForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    form = TestEquipmentForm()
    if not form.validate():
        current_app.logger.info("Narda inputs are not valid.")
        return jsonify({"errors": form.errors})
    print(request.form['action'], "ACTION NAME")
    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureNarda

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id,
                                             form.data['interval'] + 15)

    current_app.logger.info("'Narda' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'Narda' measurement.")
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
            current_app.logger.info("'Narda' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule narda")

    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureNarda
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    meausure_form = TestEquipmentForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(meausure_form.data['name'], meausure_form.data,
                                             measure_service.equipment_db.id, meausure_form.data['interval'] + 15)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    # scheduler.get_schedule(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
