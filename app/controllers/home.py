import app
import json

from flask import jsonify
from flask import render_template, Blueprint, current_app

from app.models import db_session
from app.models import Equipment


blueprint = Blueprint(
    'home',
    __name__,
    template_folder='../templates'
)

kernel = app.kernel()

# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html',e),500

# current_app.logger.setLevel(logging.DEBUG)

# flask_app.logger.addHandler(logging.getLogger(__name__))


@blueprint.route("/api/audio-toggle/<slug>", methods=['GET'])
def toggle_audio_view(slug):
    current_app.is_working.toggle_audio(slug)
    return jsonify(dict(
        msg="Success"
    ))


@blueprint.route("/")
def index():
    json_queue_ids = json.dumps(kernel.current_workstation.queue_ids)

    return render_template(
        "home/index.html",
        queue_ids=json_queue_ids
    )


STATION_CONTROLLER_STATES = {
    'running': 'Fut',
    'error': 'Hiba',
    'pending': 'Fuggoben'
}


@blueprint.route("/station_controller_state")
def station_controller_state():
    """
    Current state of the station contoller
    :return:
    """
    station_controller_state = app.kernel().state
    return jsonify({
        'state': station_controller_state,
        'message': STATION_CONTROLLER_STATES[station_controller_state]
    })


@blueprint.route('/list-instruments')
def inst_test():
    equipments = db_session.query(Equipment).all()

    rtrn = ""

    for equipment in equipments:
        rtrn += "<strong>" + equipment.name + "</strong><br>"
        for instrument in equipment.instruments:
            rtrn += ("-" + instrument.name + ": " + instrument.visa_addr + "<br>")

        rtrn += "<hr>"
    return rtrn


