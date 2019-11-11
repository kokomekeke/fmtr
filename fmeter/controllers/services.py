import fmeter

from flask import jsonify
from flask import Blueprint
from flask import current_app

from fmeter.models import (
    db_session,
    Equipment
)
from fmeter.service_requests import get_service_state

kernel = fmeter.get_kernel()

blueprint = Blueprint(
    name='services',
    import_name=__name__,
    template_folder='../templates'
)


@blueprint.route("/api/audio-toggle/<slug>", methods=['GET'])
def toggle_audio_view(slug):
    kernel.service('is_working').toggle_audio(slug)
    return jsonify({
        'msg': "Success"
    })


@blueprint.route('/api/services')
def api_services_status():
    """
    Services status endpoint for <fmeter-services-widget>
    :return: JSON of service info JSONs
    """

    return jsonify({
        'db_cleanup':     get_service_state('db_cleanup'),
        'is_working':     get_service_state('is_working'),
        'db_replication': get_service_state('db_replication')
    })


@blueprint.route('/api/services/<service_slug>/toggle-enabled', methods=['POST'])
@fmeter.administrator_permission.require(http_exception=403)
def api_services_toggle_enabled(service_slug):
    """
    Endpoint to toggle service "enabled" flag
    :return: JSON response with msg and new_value
    """
    new_value = not kernel.service(service_slug).enabled
    kernel.service(service_slug).enabled = new_value

    return jsonify(dict(
        msg=f"{service_slug} sikeresen {'engedélyezve' if new_value else 'letiltva'}!",
        new_value=new_value
    ))


@blueprint.route('/api/services/<service_name>/info')
def api_service_info(service_name: str):
    """
    Endpoint provide information about the server, polled by <fmeter-workstation-info>
    :return: JSON repr of current state of service
    """
    return jsonify(get_service_state(service_name))


@blueprint.route('/debug/list-instruments')
def instruments_list():
    """
    :return: HTML response listing all currently available Instruments
    """
    equipments = db_session.query(Equipment).all()

    rtrn = ""

    for equipment in equipments:
        rtrn += "<strong>" + equipment.name + "</strong><br>"
        for instrument in equipment.instruments:
            rtrn += ("-" + instrument.name + ": " + instrument.visa_addr + "<br>")

        rtrn += "<hr>"
    return rtrn