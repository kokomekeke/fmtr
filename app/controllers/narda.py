from flask import render_template, Blueprint, request, jsonify
import app
from app.measurements import MeasureNarda
from app.exceptions import *

blueprint = Blueprint(
    'narda',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/narda")
def index():
    return render_template("narda/index.html")


@blueprint.route("/narda/start_stream", methods=['POST'])
def start_stream():
    post = request.form
    # TODO post check / transform

    measure = app.kernel().service('narda')

    try:
        measure.config_equipment(post)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"error": e.args[0]})

    return ''
