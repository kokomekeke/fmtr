from flask import render_template, Blueprint, request, jsonify
import app
from app.exceptions import *
from app.forms.occupancy_hp import OccupancyHPForm
from app.measurements.occupancy_hp import MeasureOccupancyHP

blueprint = Blueprint(
    'occupancy_hp',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/occupancy_hp")
def index():
    form = OccupancyHPForm()
    return render_template("occupancy_hp/index.html", form=form)


@blueprint.route("/occupancy_hp/start_stream", methods=['POST'])
def start_stream():
    form = OccupancyHPForm()
    if not form.validate():
        return jsonify({"errors": form.errors})

    measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP

    try:
        # print(form.data)
        measure.config_equipment(config=form.data)
        measure.do_measure()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return ''
