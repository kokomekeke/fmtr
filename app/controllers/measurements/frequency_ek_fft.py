from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.frequency_ek_fft import FrequencyEKFFTForm
from app.measurements.frequency_ek_fft import MeasureFrequencyEKFFT

blueprint = Blueprint(
    'measurements.frequency_ek_fft',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/frequency_ek_fft")
def index():
    measure = app.kernel().service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT

    if measure.is_working:
        form = FrequencyEKFFTForm(**measure.config)
    else:
        form = FrequencyEKFFTForm()

    return render_template("measurements/frequency_ek_fft/index.html", form=form, measure=measure)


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
