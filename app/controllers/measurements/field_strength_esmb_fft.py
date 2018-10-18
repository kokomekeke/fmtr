from datetime import datetime
import time
from copy import deepcopy
from datetime import timedelta
from app.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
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
from app.forms.measurements.field_strength_esmb_fft import FieldStrengthESMBFFTForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB
from app.measurements.field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT
from app.scheduler import Scheduler
from app.utils import redirect_url
from app.models import Measure
import jsonpickle

MEASUREMENT_SLUG = 'field_strength_esmb_fft'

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
    form = FieldStrengthESMBFFTForm(**jsonpickle.decode(measure.config))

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
    form = FieldStrengthESMBFFTForm()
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
    print("create get esmb fft")
    esmb_measure = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB

    if esmb_measure.is_working:
        esmb_form = FieldStrengthESMBForm(**esmb_measure.config, prefix='esmb_')
    else:
        esmb_form = FieldStrengthESMBForm(prefix='esmb_')

    fft_measure = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthESMBFFT
    sched_form = SchedulerForm()

    if fft_measure.is_working:
        fft_form = FieldStrengthESMBFFTForm(**fft_measure.config, prefix='fft_')
    else:
        fft_form = FieldStrengthESMBFFTForm(prefix='fft_')

    return render_template(
        "measurements/" + MEASUREMENT_SLUG + "/index.html",
        sched_form=sched_form,
        fft_form=fft_form,
        esmb_form=esmb_form,
        fft_measure=fft_measure,
        measure=fft_measure,  # schedule modal miatt
        esmb_measure=esmb_measure
    )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate esmb fft")
    fft_form = FieldStrengthESMBFFTForm(prefix='fft_')
    esmb_form = FieldStrengthESMBForm(prefix='esmb_')
    if not fft_form.validate() and esmb_form.validate():
        return jsonify({
            "errors": {**fft_form, **esmb_form}
        })

    return jsonify({"status": 1})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    fft_form = FieldStrengthESMBFFTForm(prefix='fft_')
    esmb_form = FieldStrengthESMBForm(prefix='esmb_')
    if not fft_form.validate() or not esmb_form.validate():
        return jsonify({
            "errors": {**fft_form, **esmb_form}
        })

    esmb_measure_service = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB
    fft_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthESMBFFT

    esmb_measure = MeasureFactory.create_and_save(
        fft_form.data['name'],
        esmb_form.data,
        esmb_measure_service.equipment_db.id,
        int(esmb_form.data['interval']) + 5)

    fft_from_data_with_esmb_id = fft_form.data
    fft_from_data_with_esmb_id['esmb_id'] = esmb_measure.id

    fft_measure = MeasureFactory.create_and_save(
        fft_form.data['name'],
        fft_from_data_with_esmb_id,
        fft_measure_service.equipment_db.id,
        int(fft_form.data['avg_no_f']) + 5)

    current_app.logger.info("'Field strength ESMB FFT' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.warning("Current user no permission to run 'Field strength ESMB FFT' measurement.")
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

        fft_scheduler = Scheduler()
        fft_scheduler.set_measure(fft_measure)
        fft_scheduler.set_measure_time(fft_measure.run_time)
        fft_scheduler.set_immediate_run_type()
        fft_scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
             'type': 'date'})

        try:
            # FIXME: Ez biztos jó így?, nem az esmb_fft_frequency_corr-ból lett másolva?
            esmb_scheduler.schedule()
            time.sleep(2)
            fft_scheduler.schedule()

            current_app.logger.info("'Field strength ESMB FFT' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule esmb fft")
    fft_measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthESMBFFT
    esmb_measure_service = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB
    sched_form = SchedulerForm()
    fft_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    fft_form = FieldStrengthESMBFFTForm(prefix='chart_data_fft_')
    esmb_form = FieldStrengthESMBForm(prefix='chart_data_esmb_')

    esmb_measure = MeasureFactory.create_and_save(fft_form.data['name'], esmb_form.data,
                                                  esmb_measure_service.equipment_db.id,
                                                  int(esmb_form.data['interval']) + 5)
    d = fft_form.data
    d['esmb_id'] = esmb_measure.id
    print('esmb id:'+str(d['esmb_id']))
    fft_measure = MeasureFactory.create_and_save(fft_form.data['name'], d, fft_measure_service.equipment_db.id,
                                                 int(fft_form.data['avg_no_f']) + 5)

    esmb_scheduler = Scheduler()
    esmb_scheduler.set_measure(esmb_measure)
    esmb_scheduler.set_measure_time(esmb_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    esmb_scheduler.set_schedule_data(sched_form.data)

    if sched_form.type.data == 'interval':
        fft_sched_form.start_date.data = sched_form.start_date.data + timedelta(seconds=2)
    else:
        fft_sched_form.run_date.data = sched_form.run_date.data + timedelta(seconds=2)

    fft_scheduler = Scheduler()
    fft_scheduler.set_measure(fft_measure)
    fft_scheduler.set_measure_time(fft_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    fft_scheduler.set_schedule_data(fft_sched_form.data)

    if not fft_scheduler.validate() or not esmb_scheduler.validate():
        errors = {}
        errors.update(fft_scheduler.errors)
        errors.update(esmb_scheduler.errors)
        return jsonify({"errors": errors})

    esmb_scheduler.schedule()
    fft_scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
