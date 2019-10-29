import fmeter

from flask import jsonify
from flask import Blueprint
from flask import current_app

from fmeter.models import (
    db_session,
    Equipment
)

kernel = fmeter.get_kernel()

blueprint = Blueprint(
    name='services',
    import_name=__name__,
    template_folder='../templates'
)


@blueprint.route("/api/audio-toggle/<slug>", methods=['GET'])
def toggle_audio_view(slug):
    current_app.extensions['is_working'].toggle_audio(slug)
    return jsonify({
        'msg': "Success"
    })


@blueprint.route('/api/services')
@blueprint.route('/api/services/status-list')
def api_services_status():
    """
    Services status endpoint for <fmeter-services-widget>
    :return:
    """
    db_replication = current_app.extensions['db_replication'].info if current_app.extensions.get('db_replication') else None

    return jsonify({
        'db_cleanup':     current_app.extensions['db_cleanup'].info,
        'is_working':     current_app.extensions['is_working'].info,
        'db_replication': db_replication
    })


@blueprint.route('/api/services/<service_name>/toggle-enabled', methods=['POST'])
@fmeter.administrator_permission.require(http_exception=403)
def api_services_toggle_enabled(service_name):
    """
    Endpoint to toggle DbBackupService "enabled" flag
    :return: JSON response with msg and new_value
    """
    new_value = not kernel.service(service_name).enabled
    kernel.service(service_name).enabled = new_value

    return jsonify(dict(
        msg=f"{service_name} sikeresen {'engedélyezve' if new_value else 'letiltva'}!",
        new_value=new_value
    ))


@blueprint.route('/api/services/<service_name>/info')
def api_service_info(service_name):
    """
    Endpoint provide information about the server, polled by <fmeter-workstation-info>
    :return: JSON repr of current state of service
    """
    return jsonify(
        current_app.extensions[service_name].info
    )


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