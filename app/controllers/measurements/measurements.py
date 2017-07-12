import os
import jsonpickle
from sqlalchemy import func, desc
from flask import render_template, Blueprint, request, flash, redirect, url_for, send_file
from app.exporters.base_measurement import BaseMeasurementExport
from app.label_map import LabelMap
from app.models import db_session, Measure, Equipment, MeasureRun, MeasureResult
from app.pagination import Pagination

PER_PAGE = 10

blueprint = Blueprint(
    'measurements.measurements',
    __name__,
    template_folder='../../templates'
)


@blueprint.route("/measurements/<string:equipment_slug>", methods=['GET'])
def index(equipment_slug):

    equipment = Equipment.query.filter(Equipment.slug == equipment_slug).first()
    measures = Measure.query.join(Equipment).filter(Equipment.id == equipment.id).all()

    return render_template('measurements/index.html', equipment=equipment, measures=measures)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>", defaults={'page': 1}, methods=['GET'])
@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>page/<int:page>", methods=['GET'])
def results(equipment_slug, run_id, page):

    equipment = Equipment.query.filter(Equipment.slug == equipment_slug).first()
    measure_run = MeasureRun.query.get(run_id)

    exporter = BaseMeasurementExport(measure_run)
    exports = exporter.get_exports_list()

    total_count = db_session.query(func.count(MeasureResult.id)).filter(MeasureResult.measure_run_id == measure_run.id).scalar()
    pagination = Pagination(total_count, page, PER_PAGE)
    if pagination.is_valid:
        offset = (page - 1) * PER_PAGE
        measure_query = db_session.query(MeasureResult) \
            .filter(MeasureResult.measure_run_id == measure_run.id) \
            .order_by(desc(MeasureResult.created_at)) \
            .limit(PER_PAGE).offset(offset)

        measure_results = measure_query.all()
    else:
        measure_results = None

    return render_template(
        'measurements/results.html',
        measure_run=measure_run,
        measure=measure_run.measure,
        measure_config=LabelMap.get_label_value_map(equipment.slug, jsonpickle.decode(measure_run.measure.config)),
        measure_results=measure_results,
        pagination=pagination,
        exports=exports
    )

@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export", methods=['POST'])
def export(equipment_slug, run_id):
    measure_run = MeasureRun.query.get(run_id)
    measure_result_ids = request.form.getlist('export')
    measure_result_ids = [int(id) for id in measure_result_ids] if len(measure_result_ids) else None

    export = BaseMeasurementExport(measure_run)
    export.export(measure_result_ids)

    return export.download_response()

@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download/<string:file_name>", methods=['GET'])
def download_export(equipment_slug, run_id, file_name):
    file_path = os.path.join(BaseMeasurementExport.EXPORT_FOLDER, run_id, file_name)

    return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)