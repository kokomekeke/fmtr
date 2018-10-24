from datetime import datetime
import time
from copy import deepcopy
from datetime import timedelta
from app.forms.measurements.sat_tandberg import SATTandbergForm
from app.forms.measurements.adam_relay import AdamRELAYForm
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
from app.forms.measurements.urh_band_measure_hp_tandberg import URHBandMeasureHPTandbergForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.sat_tandberg import MeasureServiceSATTandberg
from app.measurements.urh_band_measure_hp_tandberg import MeasureURHBandMeasureServiceHPTandberg
from app.scheduler import Scheduler
from app.utils import redirect_url
from app.models import Measure
import jsonpickle

MEASUREMENT_SLUG = 'urh_band_measure_hp_tandberg'

blueprint = Blueprint(
    'measurements.' + MEASUREMENT_SLUG,
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/edit/<int:measure_id>", methods=['GET', 'POST'])
def edit(measure_id):
    if app.kernel().service(MEASUREMENT_SLUG).get_is_working():
        cur_measure_id = app.kernel().service(MEASUREMENT_SLUG).measure.id
        if measure_id is cur_measure_id:
            flash("Nem szerkeszthető olyan mérés ami fut")
            return redirect(redirect_url('measurements.' + MEASUREMENT_SLUG))
    measure = db_session.query(Measure).get(measure_id)
    measure_obj = MeasureFactory.create(measure.name, jsonpickle.decode(measure.config), measure.equipment_id,
                                        measure.run_time)

    sched_form = SchedulerForm()
    form = SATTandbergForm(**jsonpickle.decode(measure.config))

    edit_switch = True
    return render_template("measurements/narda/edit.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure,
                           isEdit=edit_switch
                           )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/store_edit/<int:id>", methods=['POST'])
def store_edit(id):
    print("store narda in edit")
    form = URHBandMeasureHPTandbergForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service('narda')  # type: MeasureNarda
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
    print("create get urh hp")
    tandberg_measure = app.kernel().service('tandberg_relay')  # type: MeasureServiceSATTandberg

    if tandberg_measure.is_working:
        tandberg_form = SATTandbergForm(**tandberg_measure.config, prefix='tandberg_')
    else:
        tandberg_form = SATTandbergForm(prefix='tandberg_')

    hp_measure = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureURHBandMeasureServiceHPTandberg
    sched_form = SchedulerForm()

    if hp_measure.is_working:
        hp_form = URHBandMeasureHPTandbergForm(**hp_measure.config, prefix='hp_')
    else:
        hp_form = URHBandMeasureHPTandbergForm(prefix='hp_')

    return render_template(
        "measurements/" + MEASUREMENT_SLUG + "/index.html",
        sched_form=sched_form,
        hp_form=hp_form,
        tandberg_form=tandberg_form,
        hp_measure=hp_measure,
        measure=hp_measure,  # schedule modal miatt
        tandberg_measure=tandberg_measure
    )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate urh tandberg")
    hp_form = URHBandMeasureHPTandbergForm(prefix='hp_')
    tandberg_form = SATTandbergForm(prefix='tandberg_')
    if not hp_form.validate() and hp_form.validate():
        return jsonify({
            "errors": {**hp_form, **tandberg_form}
        })

    return jsonify({"status": 1})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store hp urh")
    hp_form = URHBandMeasureHPTandbergForm(prefix='hp_')
    tandberg_form = SATTandbergForm(prefix='tandberg_')
    if not hp_form.validate() or not tandberg_form.validate():
        return jsonify({
            "errors": {**hp_form, **tandberg_form}
        })

    tandberg_measure_service = app.kernel().service('tandberg_relay')  # type: MeasureServiceSATTandberg
    hp_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureURHBandMeasureServiceHPTandberg

    tandberg_measure = MeasureFactory.create_and_save(
        hp_form.data['name'],
        tandberg_form.data,
        tandberg_measure_service.equipment_db.id,
        int(tandberg_form.data['interval']) + 5)

    hp_from_data_with_tandberg_id = hp_form.data
    hp_from_data_with_tandberg_id['tandberg_id'] = tandberg_measure.id

    hp_measure = MeasureFactory.create_and_save(
        hp_form.data['name'],
        hp_from_data_with_tandberg_id,
        hp_measure_service.equipment_db.id,
        int(hp_form.data['interval']) + 5)

    current_app.logger.info("'URH band' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.warning("Current user no permission to run 'HP urh' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        tandberg_scheduler = Scheduler()
        tandberg_scheduler.set_measure(tandberg_measure)
        tandberg_scheduler.set_measure_time(tandberg_measure.run_time)
        tandberg_scheduler.set_immediate_run_type()
        tandberg_scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        try:
            # FIXME: Ez biztos jó így?
            tandberg_scheduler.schedule()
            #time.sleep(2)
            #adam_scheduler.schedule()
            print('tandberg to sch')

            current_app.logger.info("'URH HP' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

        hp_scheduler = Scheduler()
        hp_scheduler.set_measure(hp_measure)
        hp_scheduler.set_measure_time(hp_measure.run_time)
        hp_scheduler.set_immediate_run_type()
        hp_scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        try:
            # FIXME: Ez biztos jó így?
            hp_scheduler.schedule()
            #time.sleep(2)
            #adam_scheduler.schedule()

            current_app.logger.info("'URH HP' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule urh hp")
    hp_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureURHBandMeasureServiceHP
    tandberg_measure_service = app.kernel().service('tandberg_relay')  # type: MeasureServiceSATTandberg
    sched_form = SchedulerForm()
    hp_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    hp_form = URHBandMeasureHPTandbergForm(prefix='chart_data_hp_')
    tandberg_form = SATTandbergForm(prefix='chart_data_tandberg_')

    tandberg_measure = MeasureFactory.create_and_save(hp_form.data['name'], tandberg_form.data,
                                                  tandberg_measure_service.equipment_db.id,
                                                  int(tandberg_form.data['interval']) + 5)
    d = hp_form.data
    d['tandberg_id'] = tandberg_measure.id
    hp_measure = MeasureFactory.create_and_save(hp_form.data['name'], d, hp_measure_service.equipment_db.id,
                                                 int(hp_form.data['interval']) + 5)

    tandberg_scheduler = Scheduler()
    tandberg_scheduler.set_measure(tandberg_measure)
    tandberg_scheduler.set_measure_time(tandberg_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    tandberg_scheduler.set_schedule_data(sched_form.data)

    if sched_form.type.data == 'interval':
        hp_sched_form.start_date.data = sched_form.start_date.data + timedelta(seconds=2)
    else:
        hp_sched_form.run_date.data = sched_form.run_date.data + timedelta(seconds=2)

    hp_scheduler = Scheduler()
    hp_scheduler.set_measure(hp_measure)
    hp_scheduler.set_measure_time(hp_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    hp_scheduler.set_schedule_data(hp_sched_form.data)

    if not hp_scheduler.validate() or not tandberg_scheduler.validate():
        errors = {}
        errors.update(hp_scheduler.errors)
        errors.update(tandberg_scheduler.errors)
        return jsonify({"errors": errors})

    tandberg_scheduler.schedule()
    hp_scheduler.schedule()


    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
