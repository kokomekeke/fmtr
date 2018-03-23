from datetime import datetime
import time
from copy import deepcopy
from datetime import timedelta
from app.forms.measurements.esmb_urh import EsmbURHForm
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
from app.forms.measurements.urh_demodulation import URHDemodulationForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.esmb_urh import MeasureServiceEsmbURH
from app.measurements.urh_demoduation import MeasureServiceURHDemodulation
from app.scheduler import Scheduler
from app.utils import redirect_url
from app.models import Measure
import jsonpickle

MEASUREMENT_SLUG = 'urh_demodulation'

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
    measure = Measure.query.get(measure_id)
    measure_obj = MeasureFactory.create(measure.name, jsonpickle.decode(measure.config), measure.equipment_id,
                                        measure.run_time)

    sched_form = SchedulerForm()
    form = URHDemodulationForm(**jsonpickle.decode(measure.config))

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
    form = URHDemodulationForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service('narda')  # type: MeasureNarda
    measure = Measure.query.get(id)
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
    print("create get esmb demodulation")
    esmb_measure = app.kernel().service('esmb_urh')  # type: MeasureServiceEsmbURH

    if esmb_measure.is_working:
        esmb_form = EsmbURHForm(**esmb_measure.config, prefix='esmb_')
    else:
        esmb_form = EsmbURHForm(prefix='esmb_')

    demodulation_measure = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceURDDeomudulation
    sched_form = SchedulerForm()

    if demodulation_measure.is_working:
        demodulation_form = URHDemodulationForm(**demodulation_measure.config, prefix='demodulation_')
    else:
        demodulation_form = URHDemodulationForm(prefix='demodulation_')

    return render_template(
        "measurements/" + MEASUREMENT_SLUG + "/index.html",
        sched_form=sched_form,
        demodulation_form=demodulation_form,
        esmb_form=esmb_form,
        demodulation_measure=demodulation_measure,
        measure=demodulation_measure,  # schedule modal miatt
        esmb_measure=esmb_measure
    )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate esmb demodulation")
    demodulation_form = URHDemodulationForm(prefix='demodulation_')
    esmb_form = EsmbURHForm(prefix='esmb_')
    if not demodulation_form.validate() and esmb_form.validate():
        return jsonify({
            "errors": {**demodulation_form, **esmb_form}
        })

    return jsonify({"status": 1})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    demodulation_form = URHDemodulationForm(prefix='demodulation_')
    esmb_form = EsmbURHForm(prefix='esmb_')
    if not demodulation_form.validate() or not esmb_form.validate():
        return jsonify({
            "errors": {**demodulation_form, **esmb_form}
        })

    esmb_measure_service = app.kernel().service('esmb_urh')  # type: MeasureServiceEsmbURH
    demodulation_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceURHDemodulation

    esmb_measure = MeasureFactory.create_and_save(
        demodulation_form.data['name'],
        esmb_form.data,
        esmb_measure_service.equipment_db.id,
        int(esmb_form.data['interval']) + 5)

    demodulation_from_data_with_esmb_id = demodulation_form.data
    demodulation_from_data_with_esmb_id['esmb_id'] = esmb_measure.id

    demodulation_measure = MeasureFactory.create_and_save(
        demodulation_form.data['name'],
        demodulation_from_data_with_esmb_id,
        demodulation_measure_service.equipment_db.id,
        int(demodulation_form.data['avg_time_f']) + 5)

    current_app.logger.info("' Dem' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.warning("Current user no permission to run 'Dem' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        esmb_scheduler = Scheduler()
        esmb_scheduler.set_measure(esmb_measure)
        esmb_scheduler.set_measure_time(esmb_measure.run_time)
        esmb_scheduler.set_immediate_run_type()
        esmb_scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        demodulation_scheduler = Scheduler()
        demodulation_scheduler.set_measure(demodulation_measure)
        demodulation_scheduler.set_measure_time(demodulation_measure.run_time)
        demodulation_scheduler.set_immediate_run_type()
        demodulation_scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        try:
            # FIXME: Ez biztos jó így?, nem az esmb_demodulation_frequency_corr-ból lett másolva?
            esmb_scheduler.schedule()
            time.sleep(2)
            demodulation_scheduler.schedule()

            current_app.logger.info("'Field strength ESMB demodulation' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule esmb demodulation")
    demodulation_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceURHDemodulation
    esmb_measure_service = app.kernel().service('esmb_urh')  # type: MeasureServiceEsmbURH
    sched_form = SchedulerForm()
    demodulation_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    demodulation_form = URHDemodulationForm(prefix='chart_data_demodulation_')
    esmb_form = EsmbURHForm(prefix='chart_data_esmb_')

    esmb_measure = MeasureFactory.create_and_save(demodulation_form.data['name'], esmb_form.data,
                                                  esmb_measure_service.equipment_db.id,
                                                  int(esmb_form.data['interval']) + 5)
    d = demodulation_form.data
    d['esmb_id'] = esmb_measure.id
    print('esmb id:'+str(d['esmb_id']))
    demodulation_measure = MeasureFactory.create_and_save(demodulation_form.data['name'], d, demodulation_measure_service.equipment_db.id,
                                                 int(demodulation_form.data['avg_time_f']) + 5)

    esmb_scheduler = Scheduler()
    esmb_scheduler.set_measure(esmb_measure)
    esmb_scheduler.set_measure_time(esmb_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    esmb_scheduler.set_schedule_data(sched_form.data)

    if sched_form.type.data == 'interval':
        demodulation_sched_form.start_date.data = sched_form.start_date.data + timedelta(seconds=2)
    else:
        demodulation_sched_form.run_date.data = sched_form.run_date.data + timedelta(seconds=2)

    demodulation_scheduler = Scheduler()
    demodulation_scheduler.set_measure(demodulation_measure)
    demodulation_scheduler.set_measure_time(demodulation_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    demodulation_scheduler.set_schedule_data(demodulation_sched_form.data)

    if not demodulation_scheduler.validate() or not esmb_scheduler.validate():
        errors = {}
        errors.update(demodulation_scheduler.errors)
        errors.update(esmb_scheduler.errors)
        return jsonify({"errors": errors})

    esmb_scheduler.schedule()
    demodulation_scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
