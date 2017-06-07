from flask import render_template, Blueprint, jsonify
import app
from app.exceptions import *
from app.forms.narda import NardaForm
from app.measurements.narda import MeasureNarda

blueprint = Blueprint(
    'narda',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/narda")
def index():
    form = NardaForm()
    return render_template("narda/index.html", form=form)


@blueprint.route("/narda/start_stream", methods=['POST'])
def start_stream():
    form = NardaForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('narda')

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return ''
