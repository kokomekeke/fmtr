from datetime import datetime
import time
from copy import deepcopy
from datetime import timedelta
from flask import render_template, Blueprint, jsonify, request,current_app,redirect,flash
import app
from app.exceptions import *
from app.forms.measurements.esmb_fft_frequency_corr import FieldStrengthESMBFFTCorrForm
from app.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.factory import MeasureFactory
from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB
from app.measurements.esmb_fft_frequency_corr import MeasureServiceESMBFFTfrequencycorrection
from app.scheduler import Scheduler
from app.measurements.field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT


blueprint = Blueprint(
    'measurements.esmb_fft_frequency_corr',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/esmb_fft_frequency_corr/create")
def create_get():
    print("create get esmb fft")
    esmb_measure = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB

    if esmb_measure.is_working:
        esmb_form = FieldStrengthESMBForm(**esmb_measure.config, prefix='esmb_')
    else:
        esmb_form = FieldStrengthESMBForm(prefix='esmb_')

    fft_measure = app.kernel().service('esmb_fft_frequency_corr')  # type: MeasureServiceESMBFFTfrequencycorrection
    sched_form = SchedulerForm()

    if fft_measure.is_working:
        fft_form = FieldStrengthESMBFFTCorrForm(**fft_measure.config, prefix='fft_')
    else:
        fft_form = FieldStrengthESMBFFTCorrForm(prefix='fft_')

    return render_template("measurements/esmb_fft_frequency_corr/index.html",
                           sched_form=sched_form,
                           fft_form=fft_form,
                           esmb_form=esmb_form,
                           fft_measure=fft_measure,
                           measure=fft_measure,  # schedule modal miatt
                           esmb_measure=esmb_measure
                           )


@blueprint.route("/measurements/esmb_fft_frequency_corr/validate", methods=['POST'])
def validate():
    print("validate esmb fft")
    form = FieldStrengthESMBFFTCorrForm(prefix='fft_')
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/esmb_fft_frequency_corr", methods=['POST'])
@app.all_modify_permission.require()
def store():
    fft_form = FieldStrengthESMBFFTCorrForm(prefix='fft_')
    esmb_form = FieldStrengthESMBForm(prefix='esmb_')
    if not fft_form.validate() or not esmb_form.validate():
        errors = {}
        errors.update(fft_form.errors)
        errors.update(esmb_form.errors)
        return jsonify({"errors": errors})

    esmb_measure_service = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB
    fft_measure_service = app.kernel().service('esmb_fft_frequency_corr')  # type: MeasureServiceFieldStrengthESMBFFT

    esmb_measure = MeasureFactory.create_and_save(fft_form.data['name'], esmb_form.data, esmb_measure_service.equipment_db.id, int(esmb_form.data['interval']) + 5)
    d = fft_form.data
    d['esmb_id'] = esmb_measure.id
    fft_measure = MeasureFactory.create_and_save(fft_form.data['name'], d, fft_measure_service.equipment_db.id, int(fft_form.data['avg_time_f']) + 5)

    current_app.logger.info("'ESMB FFT frequency correction' measurement inputs saved.")

    if not app.all_run_permission.can():
        current_app.logger.info("Current user no permission to run 'ESMB FFT frequency correction' measurement.")
        abort(403)

    if request.form['action'] == 'start':
        # ha azonnal el kell indítani akkor
        # beidőzítjük az aktuális dátum idővel
        esmb_scheduler = Scheduler()
        esmb_scheduler.set_measure(esmb_measure)
        esmb_scheduler.set_measure_time(esmb_measure.run_time)
        esmb_scheduler.set_immediate_run_type()
        esmb_scheduler.set_schedule_data({'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'%Y-%m-%d %H:%M:%S'), 'type': 'date'})

        fft_scheduler = Scheduler()
        fft_scheduler.set_measure(fft_measure)
        fft_scheduler.set_measure_time(fft_measure.run_time)
        fft_scheduler.set_immediate_run_type()
        fft_scheduler.set_schedule_data({'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'%Y-%m-%d %H:%M:%S'), 'type': 'date'})

        try:
            esmb_scheduler.schedule()
            time.sleep(2)
            fft_scheduler.schedule()
            current_app.logger.info("'ESMB FFT frequency correction' measurement scheduled.")
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/esmb_fft_frequency_corr/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule():
    print("schedule esmb fft")
    fft_measure_service = app.kernel().service('esmb_fft_frequency_corr')  # type: MeasureServiceFieldStrengthESMBFFT
    esmb_measure_service = app.kernel().service('field_strength_esmb')  # type: MeasureServiceFieldStrengthESMB
    sched_form = SchedulerForm()
    fft_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    fft_form = FieldStrengthESMBFFTCorrForm(prefix='chart_data_fft_')
    esmb_form = FieldStrengthESMBForm(prefix='chart_data_esmb_')

    esmb_measure = MeasureFactory.create_and_save(fft_form.data['name'], esmb_form.data, esmb_measure_service.equipment_db.id, int(esmb_form.data['interval'])+5)
    d = fft_form.data
    d['esmb_id'] = esmb_measure.id
    fft_measure = MeasureFactory.create_and_save(fft_form.data['name'], d, fft_measure_service.equipment_db.id, int(fft_form.data['avg_time_f'])+5)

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
