import datetime
import time
from copy import deepcopy
from datetime import timedelta
from app.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.measurements.field_strength_esmb_fft import FieldStrengthESMBFFTForm
from app.forms.scheduler_form import SchedulerForm
from app.measurements.field_strength_esmb import MeasureFieldStrengthESMB
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT
from app.scheduler import Scheduler

blueprint = Blueprint(
    'measurements.field_strength_esmb_fft',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_esmb_fft/create")
def create_get():
    esmb_measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB

    if esmb_measure.is_working:
        esmb_form = FieldStrengthESMBForm(**esmb_measure.config, prefix='esmb_')
    else:
        esmb_form = FieldStrengthESMBForm(prefix='esmb_')

    fft_measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
    sched_form = SchedulerForm()

    if fft_measure.is_working:
        fft_form = FieldStrengthESMBFFTForm(**fft_measure.config, prefix='fft_')
    else:
        fft_form = FieldStrengthESMBFFTForm(prefix='fft_')

    return render_template("measurements/field_strength_esmb_fft/index.html",
                           sched_form=sched_form,
                           fft_form=fft_form,
                           esmb_form=esmb_form,
                           fft_measure=fft_measure,
                           measure=fft_measure,  # schedule modal miatt
                           esmb_measure=esmb_measure
                           )


@blueprint.route("/measurements/field_strength_esmb_fft/validate", methods=['POST'])
def validate():
    form = FieldStrengthESMBFFTForm(prefix='fft_')
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/field_strength_esmb_fft/start_stream", methods=['POST'])
def start_stream():
    fft_form = FieldStrengthESMBFFTForm(prefix='fft_')
    esmb_form = FieldStrengthESMBForm(prefix='esmb_')
    if not fft_form.validate() or not esmb_form.validate():
        return jsonify({"errors": fft_form.errors + esmb_form.errors})

    fft_measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
    esmb_measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB

    esmb_scheduler = Scheduler()
    esmb_scheduler.set_measure(esmb_measure)
    esmb_scheduler.set_measure_time(int(esmb_form.data['interval']) + 5)
    esmb_scheduler.set_measure_data(esmb_form)
    esmb_scheduler.set_immediate_run_type()
    sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    esmb_scheduler.set_schedule_data(sched_form)

    fft_scheduler = Scheduler()
    fft_scheduler.set_measure(fft_measure)
    fft_scheduler.set_measure_time(int(fft_form.data['avg_time_f']) + 5)
    fft_scheduler.set_measure_data(fft_form)
    fft_scheduler.set_immediate_run_type()
    sched_form = SchedulerForm(data={'run_date': datetime.datetime.now(), 'type': 'date'})
    fft_scheduler.set_schedule_data(sched_form)

    # csak schedulált mérésnél kell vizsgálni az átfedéseket, a manuális egyből bekerül a process queueba
    # if not fft_scheduler.validate():
    #     return jsonify({"errors": fft_scheduler.errors})

    try:
        esmb_scheduler.schedule()
        time.sleep(2)
        fft_scheduler.schedule()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


@blueprint.route("/measurements/field_strength_esmb_fft/schedule", methods=['POST'])
def schedule():
    fft_measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
    esmb_measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB
    sched_form = SchedulerForm()
    fft_sched_form = deepcopy(sched_form)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    fft_form = FieldStrengthESMBFFTForm(prefix='chart_data_fft_')
    esmb_form = FieldStrengthESMBForm(prefix='chart_data_esmb_')

    esmb_scheduler = Scheduler()
    esmb_scheduler.set_measure(esmb_measure)
    esmb_scheduler.set_measure_time(int(esmb_form.data['interval'])+5)  # TODO mérés időtartamának számítása / becslése
    esmb_scheduler.set_measure_data(esmb_form)
    esmb_scheduler.set_schedule_data(sched_form)

    if sched_form.type.data == 'interval':
        fft_sched_form.start_date.data = sched_form.start_date.data + timedelta(seconds=2)
    else:
        fft_sched_form.run_date.data = sched_form.run_date.data + timedelta(seconds=2)

    fft_scheduler = Scheduler()
    fft_scheduler.set_measure(fft_measure)
    fft_scheduler.set_measure_time(int(fft_form.data['avg_time_f'])+5)  # TODO mérés időtartamának számítása / becslése
    fft_scheduler.set_measure_data(fft_form)
    fft_scheduler.set_schedule_data(fft_sched_form)

    if not fft_scheduler.validate() or not esmb_scheduler.validate():
        errors = {}
        errors.update(fft_scheduler.errors)
        errors.update(esmb_scheduler.errors)
        return jsonify({"errors": errors})

    esmb_scheduler.schedule()
    fft_scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
