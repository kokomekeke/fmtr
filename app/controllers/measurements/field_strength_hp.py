from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.field_strength_hp import FieldStrengthHPForm
from app.measurements.field_strength_hp import MeasureFieldStrengthHP

blueprint = Blueprint(
    'measurements.field_strength_hp',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/field_strength_hp")
def index():
    measure = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP

    if measure.is_working:
        form = FieldStrengthHPForm(**measure.config)
    else:
        form = FieldStrengthHPForm()

    return render_template("measurements/field_strength_hp/index.html", form=form, measure=measure)


@blueprint.route("/measurements/field_strength_hp/start_stream", methods=['POST'])
def start_stream():
    form = FieldStrengthHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('field_strength_hp')  # type: MeasureFieldStrengthHP

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({})
