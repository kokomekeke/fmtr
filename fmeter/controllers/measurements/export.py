import os
import traceback
from datetime import datetime
from http import HTTPStatus

from flask import (
    Blueprint,
    after_this_request,
    make_response,
    jsonify,
    request,
    send_file,
    abort
)

import fmeter
from fmeter.exceptions import (
    ExportException,
)
from fmeter.exporters import (
    SingleMeasurementExporter,
    BatchMeasurementExporter,
    MergedMeasurementExporter
)
from fmeter.models import (
    Equipment,
    MeasureRun,
    db_session,
)
from fmeter.utils import __str2time

bp = Blueprint(
    name='measurements.export',
    import_name=__name__,
    template_folder='../../templates'
)

socket = fmeter.get_kernel().socketio
kernel = fmeter.get_kernel()


@bp.route("/measurements/export/cancel", methods=['POST'])
def cancel_export():
    try:
        process_id = request.json['process_id']
        return make_response(jsonify({
            'process_id': process_id,
            'result':     "ok"
        }))

    except BaseException as e:

        return make_response(jsonify(dict(
            message=str(e),
            result='failed'
        )))


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export", methods=['POST'])
def export(equipment_slug, run_id, to_zip=False):
    start_timestamp = datetime.now()

    @after_this_request
    def cleanup(response):
        meas_export.clean_up()
        return response

    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
    measure_run = db_session.query(MeasureRun).get(run_id)
    from_time = __str2time(request.form.get('start_date'), '%Y-%m-%d %H:%M:%S')
    to_time = __str2time(request.form.get('end_date'), '%Y-%m-%d %H:%M:%S')
    meas_export = SingleMeasurementExporter(
        measure_run=measure_run,
        equipment=equipment,
        # from_time=from_time,
        # to_time=to_time,
        workstation=fmeter.get_kernel().workstation
    )

    meas_export.run()

    stop_timestamp = datetime.now()
    delta_time = (stop_timestamp - start_timestamp).total_seconds()
    fmeter.get_kernel().app.logger.warning('Export %s-%s took %s s' % (equipment_slug, run_id, delta_time))

    return meas_export.download_response()


@bp.route("/measurements/<string:equipment_slug>/export_batch", methods=['POST'])
def export_batch(equipment_slug):
    start_timestamp = datetime.now()
    response = None

    try:
        payload = request.get_json(silent=False)
        equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).one_or_none()

        try:
            options = {
                'measure_seq':        payload['checkbox_states'],
                'equipment':          equipment,
                'from_time':          __str2time(payload['from_str'], '%Y-%m-%d %H:%M:%S'),
                'to_time':            __str2time(payload['to_str'], '%Y-%m-%d %H:%M:%S'),
                'workstation':        fmeter.get_kernel().workstation,
                'with_images':        payload['generate_images'],
                'filter_to_filename': payload['filter_to_filename']
            }
        except BaseException:
            abort(HTTPStatus.BAD_REQUEST)

        import pprint
        pprint.pprint(options)

        kernel.socketio.emit("export_state", {
            'text_log': '%d darab mérés kijelölve exportra' % len(options['measure_seq']),
        })

        try:

            exporter = MergedMeasurementExporter(**options) if payload['concat_measures'] else BatchMeasurementExporter(**options)
            exporter.run()

            response = exporter.download_response()

        except BaseException as exception:
            traceback.print_exc()
            kernel.app.logger.error(exception)
            raise exception

        @after_this_request
        def cleanup(response_after):
            exporter.clean_up()
            return response_after

    except ExportException as export_exception:
        kernel.app.logger.error(export_exception)
        response = make_response(
            jsonify(message=str(export_exception)),
            HTTPStatus.INTERNAL_SERVER_ERROR
        )

    finally:
        stop_timestamp = datetime.now()
        delta_time = (stop_timestamp - start_timestamp).total_seconds()
        # kernel.app.logger.warning('Export %s-%s took %s s' % (options['from_time'], options['to_time'], delta_time))
        return response


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download/<string:file_name>",
          methods=['GET'])
def download_export(equipment_slug, run_id, file_name):
    file_path = os.path.join(kernel.app.config['EXPORT_FOLDER'], str(run_id), file_name)
    return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download_zipped/<string:file_name>",
          methods=['GET'])
def download_export_zipped(equipment_slug, run_id, file_name):
    file_path = os.path.join(kernel.app.config['EXPORT_FOLDER'], str(run_id), file_name)
    zip_file_name = file_path.replace(".csv", ".zip")
    return send_file(os.path.realpath(zip_file_name), mimetype='text/plain', as_attachment=True)