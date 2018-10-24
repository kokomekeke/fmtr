from datetime import datetime
import time
from copy import deepcopy
from datetime import timedelta

import jsonpickle

from app.forms.measurements.fft_frequency_corr import FftFrequencyCorrForm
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
from app.forms.measurements.field_strength_ek import FieldStrengthEKForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.field_strength_ek import MeasureServiceFieldStrengthEK
from app.models import db_session, Measure
from app.utils import redirect_url
from app.measurements.fft_frequency_corr import MeasureServiceFFTfrequencycorrection
from app.scheduler import Scheduler

MEASUREMENT_SLUG = 'fft_frequency_corr'

blueprint = Blueprint(
    'measurements.' + MEASUREMENT_SLUG,
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/edit/<int:measure_id>", methods=['GET', 'POST'])
def edit(measure_id):
    cur_measure_id = app.kernel().service(MEASUREMENT_SLUG).measure.id
    if measure_id is cur_measure_id:
        flash("Nem szerkeszthető olyan mérés ami fut")
        return redirect(redirect_url('measurements.narda'))
    measure = db_session.query(Measure).get(measure_id)
    measure_obj = MeasureFactory.create(
        measure.name,
        jsonpickle.decode(measure.config),
        measure.equipment_id,
        measure.run_time)

    sched_form = SchedulerForm()
    form = FftFrequencyCorrForm(**jsonpickle.decode(measure.config))

    edit_switch = True
    return render_template("measurements/" + MEASUREMENT_SLUG + "/edit.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure,
                           isEdit=edit_switch
                           )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/store_edit/<int:id>", methods=['POST'])
def store_edit(id):
    form = FftFrequencyCorrForm()
    if not form.validate():
        return jsonify({"errors": form.errors})
    measure_service = app.kernel().service(MEASUREMENT_SLUG)  # type: MeasureNarda
    measure = db_session.query(Measure).get(id)
    if request.form['action'] == 'start2' or request.form['action'] == 'save2':
        measure = MeasureFactory.create_and_save(form.data['name'], form.data, measure_service.equipment_db.id,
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
    print("create get ek fft")
    ek_measure = app.kernel().service('field_strength_ek')  # type: MeasureServiceFieldStrengthEK

    if ek_measure.is_working:
        ek_form = FieldStrengthEKForm(**ek_measure.config, prefix='ek_')
    else:
        ek_form = FieldStrengthEKForm(prefix='ek_')

    fft_measure = app.kernel().service('fft_frequency_corr')  # type: MeasureServiceFFTfrequencycorrection
    sched_form = SchedulerForm()

    if fft_measure.is_working:
        fft_form = FftFrequencyCorrForm(**fft_measure.config, prefix='fft_')
    else:
        fft_form = FftFrequencyCorrForm(prefix='fft_')

    return render_template("measurements/" + MEASUREMENT_SLUG + "/index.html",
                           sched_form=sched_form,
                           fft_form=fft_form,
                           ek_form=ek_form,
                           fft_measure=fft_measure,
                           measure=fft_measure,  # schedule modal miatt
                           ek_measure=ek_measure
                           )


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/validate", methods=['POST'])
def validate():
    print("validate ek fft")
    form = FftFrequencyCorrForm(prefix='fft_')
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG, methods=['POST'])
@app.all_modify_permission.require()
def store():
    print("store ek fft")
    fft_form = FftFrequencyCorrForm(prefix='fft_')
    ek_form = FieldStrengthEKForm(prefix='ek_')
    if not fft_form.validate() or not ek_form.validate():
        errors = {}
        errors.update(fft_form.errors)
        errors.update(ek_form.errors)
        return jsonify({"errors": errors})

    ek_measure_service = app.kernel().service('field_strength_ek')  # type: MeasureServiceFieldStrengthEK
    fft_measure_service = app.kernel().service('fft_frequency_corr')  # type: MeasureFrequencyEKFFT

    ek_measure = MeasureFactory.create_and_save(fft_form.data['name'], ek_form.data, ek_measure_service.equipment_db.id,
                                                int(ek_form.data['interval']) + 5)
    d = fft_form.data
    d['ek_id'] = ek_measure.id
    fft_measure = MeasureFactory.create_and_save(fft_form.data['name'], d, fft_measure_service.equipment_db.id,
                                                 int(fft_form.data['avg_no_f']) + 5)

    current_app.logger.info("'FFT frequency correction' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'FFT frequency correction' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        ek_scheduler = Scheduler()
        ek_scheduler.set_measure(ek_measure)
        ek_scheduler.set_measure_time(ek_measure.run_time)
        ek_scheduler.set_immediate_run_type()
        ek_scheduler.set_schedule_data(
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
            ek_scheduler.schedule()
            time.sleep(2)
            fft_scheduler.schedule()
            current_app.logger.info("'FFT frequency correction' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/" + MEASUREMENT_SLUG + "/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("fft frequency corr")
    fft_measure_service = app.kernel().service('fft_frequency_corr')  # type: MeasureFrequencyEKFFT
    ek_measure_service = app.kernel().service('field_strength_ek')  # type: MeasureServiceFieldStrengthEK
    sched_form = SchedulerForm()
    fft_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    fft_form = FftFrequencyCorrForm(prefix='chart_data_fft_')
    ek_form = FieldStrengthEKForm(prefix='chart_data_ek_')

    ek_measure = MeasureFactory.create_and_save(fft_form.data['name'], ek_form.data, ek_measure_service.equipment_db.id,
                                                int(ek_form.data['interval']) + 5)
    d = fft_form.data
    d['ek_id'] = ek_measure.id
    fft_measure = MeasureFactory.create_and_save(fft_form.data['name'], d, fft_measure_service.equipment_db.id,
                                                 int(fft_form.data['avg_no_f']) + 5)

    ek_scheduler = Scheduler()
    ek_scheduler.set_measure(ek_measure)
    ek_scheduler.set_measure_time(ek_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    ek_scheduler.set_schedule_data(sched_form.data)

    if sched_form.type.data == 'interval':
        fft_sched_form.start_date.data = sched_form.start_date.data + timedelta(seconds=2)
    else:
        fft_sched_form.run_date.data = sched_form.run_date.data + timedelta(seconds=2)

    fft_scheduler = Scheduler()
    fft_scheduler.set_measure(fft_measure)
    fft_scheduler.set_measure_time(fft_measure.run_time)  # TODO mérés időtartamának számítása / becslése
    fft_scheduler.set_schedule_data(fft_sched_form.data)

    if not fft_scheduler.validate() or not ek_scheduler.validate():
        errors = {}
        errors.update(fft_scheduler.errors)
        errors.update(ek_scheduler.errors)
        return jsonify({"errors": errors})

    ek_scheduler.schedule()
    fft_scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully saved and scheduled.'})
