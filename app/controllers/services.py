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
    current_app.extensions['<IsWorkingService>'].toggle_audio(slug)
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
    return jsonify(dict(
        cleanup_service=kernel.service('<CleanupService>').info,
        is_working_service=kernel.service('<IsWorkingService>').info,
        backup_service=kernel.service('<BackupService>').info
    ))


@blueprint.route('/api/services/<service_name>/toggle-enabled', methods=['POST'])
@app.administrator_permission.require(http_exception=403)
def api_services_toggle_enabled(service_name):
    """
    Endpoint to toggle BackupService "enabled" flag
    :return: JSON response with msg and new_value
    """
    lookup = dict(
        backup_service='<BackupService>',
        cleanup_service='<CleanupService>'
    )

    new_value = not kernel.service(lookup[service_name]).enabled
    kernel.service(lookup[service_name]).enabled = new_value

    return jsonify(dict(
        msg=f"{service_name} sikeresen {'engedélyezve' if new_value else 'letiltva'}!",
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


