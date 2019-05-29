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
    current_app.extensions['is_working_service'].toggle_audio(slug)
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


@blueprint.route('/api/workstation-info')
def workstation_info_api():
    """
    Endpoint provide information about the server, polled by <fmeter-workstation-info>
    :return:
    """
    import platform
    import datetime
    import time
    import os
    import psutil

    def bytes2human(n):
        # http://code.activestate.com/recipes/578019
        # >>> bytes2human(10000)
        # '9.8K'
        # >>> bytes2human(100001221)
        # '95.4M'
        symbols = ('K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y')
        prefix = {}
        for i, s in enumerate(symbols):
            prefix[s] = 1 << (i + 1) * 10
        for s in reversed(symbols):
            if n >= prefix[s]:
                value = float(n) / prefix[s]
                return '%.1f %sB' % (value, s)
        return "%s B" % n

    disks = []
    for part in psutil.disk_partitions(all=False):
        if os.name == 'nt':
            if 'cdrom' in part.opts or part.fstype == '':
                # skip cd-rom drives with no disk in it; they may raise
                # ENOENT, pop-up a Windows GUI error for a non-ready
                # partition or just hang.
                continue

        usage = psutil.disk_usage(part.mountpoint)

        if (usage.total / (1024.0 ** 3)) > 50:  # Only consider disk larger than 50GB
            disks.append(dict(
                device=part.device,
                total=bytes2human(usage.total),
                used=bytes2human(usage.used),
                free=bytes2human(usage.free),
                usage_percent=int(usage.percent),
                fs_type=part.fstype,
                mountpoint=part.mountpoint))

    cpu = dict(
        core_count=psutil.cpu_count(),
        load_percent=psutil.cpu_percent(),
        load_freq=round(psutil.cpu_freq().current / 1000, 2)
    )

    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    running_since = boot_time.isoformat(sep=" ")
    uptime_in_seconds = int(round(time.time() - psutil.boot_time()))
    uptime_formatted = "{:0>8}".format(str(datetime.timedelta(seconds=uptime_in_seconds)))

    os, name, version, _, _, _ = platform.uname()
    version = version.split('-')[0]
    os = dict(
        type=os,
        version=version,
        name=name,
        uptime=uptime_formatted,
        running_since=running_since
    )

    memory = psutil.virtual_memory()
    memory = dict(
        used=memory.used >> 30,
        total=memory.total >> 30,
        percent=memory.percent
    )

    db_handler = app.kernel().service('db_session')  # type DbHandler

    db = dict(
        pool_usage=db_handler.pool_usage_info
    )

    return jsonify(dict(
        os=os,
        cpu=cpu,
        memory=memory,
        disks=disks,
        db=db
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


