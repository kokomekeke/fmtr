from datetime import datetime
from flask import render_template, Blueprint, jsonify, request,current_app,redirect,flash
import app
from app.exceptions import *
from app.models import Measure
import jsonpickle
from app.forms.measurements.adam_relay import AdamRELAYForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.adam_relay import MeasureServiceAdamRELAY
from app.scheduler import Scheduler
from app.utils import redirect_url
blueprint = Blueprint(
    'measurements.adam_relay',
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
    form = AdamRELAYForm(**jsonpickle.decode(measure.config))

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
    form = AdamRELAYForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service('narda')  # type: MeasureNarda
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


@blueprint.route("/measurements/adam_relay/create")
def create_get():
    print("create get adam")
    measure = app.kernel().service('adam_relay')  # type: MeasureServiceAdamRELAY
    sched_form = SchedulerForm()

    if measure.is_working:
        adam_form = AdamRELAYForm(**measure.config)
    else:
        adam_form = AdamRELAYForm()

    return render_template("measurements/adam_relay/index.html",
                           sched_form=sched_form,
                           adam_form=adam_form,
                           measure=measure
                           )


@blueprint.route("/measurements/adam_relay/validate", methods=['POST'])
def validate():
    print("validate esmb")
    form = AdamRELAYForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/adam_relay", methods=['POST'])
def store():

    form = AdamRELAYForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure_service = app.kernel().service('adam_relay')  # type: MeasureServiceAdamRELAY

    if not app.all_modify_permission.can() and not app.EquipmentPermission(equipment_id=measure_service.equipment_db.id).can():
        current_app.logger.warning("Current user no permission to modify 'Adam' measurement.")
        abort(403)

    measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id, form.data['interval'] + 5)


    current_app.logger.info("'Adam' measurement inputs saved.")

    if not (app.all_run_permission.can() or app.EquipmentPermission(equipment_id=measure_service.equipment_db.id).can()):
        current_app.logger.warning("Current user no permission to run 'Adam.")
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
            current_app.logger.info("'Adam' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/adam_relay/schedule", methods=['POST'])
def schedule():

    measure_service = app.kernel().service('adam_relay')  # type: MeasureServiceAdamRELAY

    if not app.all_schedule_permission.can() and not app.EquipmentPermission(equipment_id=measure_service.equipment_db.id).can():
        current_app.logger.warning("Current user no permission to schedule 'Adam' measurement.")
        abort(403)


    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    meausure_form = AdamRELAYForm(prefix='chart_data_')
    measure = MeasureFactory.create_and_save(meausure_form.data['name'], meausure_form.data, measure_service.equipment_db.id, meausure_form.data['interval'] + 5)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
