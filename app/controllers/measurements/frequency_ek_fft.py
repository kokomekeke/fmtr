from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.frequency_ek_fft import FrequencyEKFFTForm
from app.measurements.frequency_ek_fft import MeasureFrequencyEKFFT
from app.forms.scheduler_form import SchedulerForm
from app.scheduler import Scheduler


blueprint = Blueprint(
    'measurements.frequency_ek_fft',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/frequency_ek_fft")
def index():
    measure = app.kernel().service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT
    sched_form = SchedulerForm()

    if measure.is_working:
        form = FrequencyEKFFTForm(**measure.config)
    else:
        form = FrequencyEKFFTForm()

    return render_template("measurements/frequency_ek_fft/index.html",
                           sched_form=sched_form,
                           form=form,
                           measure=measure
                           )


@blueprint.route("/measurements/frequency_ek_fft/validate", methods=['POST'])
def validate():
    form = FrequencyEKFFTForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    return jsonify({"status": 1})


@blueprint.route("/measurements/frequency_ek_fft/start_stream", methods=['POST'])
def start_stream():
    form = FrequencyEKFFTForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})


@blueprint.route("/measurements/frequency_ek_fft/schedule", methods=['POST'])
def schedule():
    measure = app.kernel().service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    chart_form = FrequencyEKFFTForm(prefix='chart_data_')

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(5)  # TODO mérés időtartamának számítása / becslése
    scheduler.set_measure_data(chart_form)
    scheduler.set_schedule_data(sched_form)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})
