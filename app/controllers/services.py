import app

from flask import jsonify
from flask import  Blueprint
from flask import current_app

from app.models import (
    db_session,
    Equipment
)

kernel = app.kernel()

blueprint = Blueprint(
    'services',
    __name__,
    template_folder='../templates'
)


@blueprint.route("/api/audio-toggle/<slug>", methods=['GET'])
def toggle_audio_view(slug):
    current_app.extensions['is_working_service'].toggle_audio(slug)
    return jsonify(dict(
        msg="Success"
    ))


@blueprint.route("/station_controller_state")
def station_controller_state():
    """
    Current state of the station contoller
    :return:
    """
    STATION_CONTROLLER_STATES = dict(
        running='Fut',
        error='Hiba',
        pending='Fuggoben'
    )

    return jsonify(dict(
        state=app.kernel().state,
        message=STATION_CONTROLLER_STATES[station_controller_state]
    ))


@blueprint.route('/api/services/status-list')
def api_services_status():
    """
    Services status endpoint for <fmeter-services-widget>
    :return:
    """

    # CleanupService status:
    running_job = kernel.service('cleanup_service').running_job
    cleanup_service = dict(
        enabled=kernel.service('cleanup_service').enabled,
        running_job=running_job['name'] if running_job else 'Nincs aktív feladat',
        number_of_pending_jobs=len(kernel.service('cleanup_service').queue)
    )

    return jsonify(dict(
        cleanup_service=cleanup_service
    ))


@blueprint.route('/api/services/cleanup_service/toggle-enabled', methods=['POST'])
@app.administrator_permission.require(http_exception=403)
def api_services_cleanup_service_toggle_enabled():
    """
    Endpoint to toggle CleanupService "enabled" flag
    :return: JSON response with msg and new_value
    """
    new_value = not kernel.service('cleanup_service').enabled
    kernel.service('cleanup_service').enabled = new_value

    return jsonify(dict(
        msg=f"CleanupService sikeresen {'engedélyezve' if new_value else 'letiltva'}!",
        new_value=new_value
    ))


@blueprint.route('/list-instruments')
def inst_test():
    """
    DEBUG ENDPOINT
    :return:
    """
    equipments = db_session.query(Equipment).all()

    rtrn = ""

    for equipment in equipments:
        rtrn += "<strong>" + equipment.name + "</strong><br>"
        for instrument in equipment.instruments:
            rtrn += ("-" + instrument.name + ": " + instrument.visa_addr + "<br>")

        rtrn += "<hr>"
    return rtrn


