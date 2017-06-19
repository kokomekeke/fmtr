from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.field_strength_esmb_fft import FieldStrengthESMBFFTForm
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT

blueprint = Blueprint(
    'measurements.field_strength_esmb_fft',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_esmb_fft")
def index():
    measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT

    if measure.is_working:
        form = FieldStrengthESMBFFTForm(**measure.config)
    else:
        form = FieldStrengthESMBFFTForm()

    return render_template("measurements/field_strength_esmb_fft/index.html", form=form, measure=measure)


@blueprint.route("/measurements/field_strength_esmb_fft/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthESMBFFTForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})
