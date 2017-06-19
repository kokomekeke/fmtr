from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.narda import NardaForm
from app.measurements.narda import MeasureNarda

blueprint = Blueprint(
    'measurements.narda',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/narda")
def index():
    measure = app.kernel().service('narda')  # type: MeasureNarda

    if measure.is_working:
        form = NardaForm(**measure.config)
    else:
        form = NardaForm()

    return render_template("measurements/narda/index.html", form=form, measure=measure)


@blueprint.route("/measurements/narda/start_stream", methods=['POST'])
def start_stream():
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('narda')  # type: MeasureNarda

    try:
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return ''
