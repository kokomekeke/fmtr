from flask import render_template, Blueprint, request, jsonify
import app
from app.exceptions import *
from app.forms.occupancy_hp import OccupancyHPForm
from app.measurements.occupancy_hp import MeasureOccupancyHP

blueprint = Blueprint(
    'measurements.occupancy_hp',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/occupancy_hp")
def index():
    measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP

    if measure.is_working:
        form = OccupancyHPForm(**measure.config)
    else:
        form = OccupancyHPForm()

    return render_template("measurements/occupancy_hp/index.html", form=form, measure=measure)


@blueprint.route("/measurements/occupancy_hp/start_stream", methods=['POST'])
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
