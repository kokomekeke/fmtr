from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.field_strength_esmb import FieldStrengthESMBForm
from app.measurements.field_strength_esmb import MeasureFieldStrengthESMB

blueprint = Blueprint(
    'measurements.field_strength_esmb',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_esmb")
def index():
    measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB

    if measure.is_working:
        form = FieldStrengthESMBForm(**measure.config)
    else:
        form = FieldStrengthESMBForm()

    return render_template("measurements/field_strength_esmb/index.html", form=form, measure=measure)


@blueprint.route("/measurements/field_strength_esmb/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthESMBForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_esmb')  # type: MeasureFieldStrengthESMB

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})
