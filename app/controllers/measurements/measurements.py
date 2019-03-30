import json
import os
import threading
import traceback
from datetime import datetime
from datetime import timedelta
from datetime import time
from time import sleep

import eventlet
import jsonpickle
from flask import Blueprint, after_this_request, make_response
from flask import jsonify
from flask import redirect
from flask import render_template
from flask import render_template_string
from flask import request
from flask import send_file
from flask import url_for
from flask import abort
from sqlalchemy import desc, asc
from sqlalchemy import func

import app
from app.exceptions import MeasureException, PersistenceException, ExportException, DisableFunctionException
from app.exporters.base_measurement import SingleMeasurementExporter, BatchMeasurementExporter, \
    MergedMeasurementExporter
from app.forms.export_form import ExportForm
from app.forms.scheduler_form import SchedulerForm
from app.label_map import LabelMap
from app.measurements.factory import MeasureFactory
from app.models import Antenna, Frame, Segmentation
from app.models import Equipment, EventLog
from app.models import Measure
from app.models import MeasureResult
from app.models import MeasureRun
from app.models import Schedule
from app.models import db_session
from app.pagination import Pagination
from app.scheduler import Scheduler
from app.utils import __str2time
from app.utils import _datetime
from app.common import RuntimeMeasure

MINOR_MEASUREMENT_NAME = 'Segédmérés "%s" méréshez'

PER_PAGE = 10

blueprint = Blueprint(
    'measurements.measurements',
    __name__,
    template_folder='../../templates'
)

scheduled_success_message = 'Mérés sikeresen mentve és ütemezve.'
scheduled_fail_message = 'Mérés ütemezése sikertelen.'
scheduled_permission_fail_message = 'Nincs joga a mérés futtatásához.'
save_permission_fail_message = "Nincs joga a mérés módosításához!"
save_success_message = 'Mérés sikeresen mentve.'
delete_success_message = 'Mérés "%s" törölve.'
create_success_message = 'Mérés "%s" létrehozva.'
save_fail_message = 'A mérés bementeinek mentése sikertelen!'
delete_fail_message = 'A mérés törlése sikertelen!'
measurement_not_editable_message = "Nem szerkeszthető olyan mérés ami fut"
export_date_error_message = 'A szűrés záró dátuma nem lehet nagyobb mint a kezdő.'
socket = app.kernel().socketio

current_kernel = app.kernel()

measurement_slug_timeseries_data = dict(
    fft_frequency_corr="freq_error",
    frequency_ek_fft="seek_level",
    field_strength_ek="median",
    esmb_fft_frequency_corr="freq_error",
    field_strength_esmb_fft="seek_level",
    field_strength_esmb="median",
    gps_request="locked",
    occupancy_hp="sweep_time",
    field_strength_hp="median",
    narda="sweep_time",
    duodem="max_index",
    urh_band_measure_hp="obw_val"
)


@current_kernel.app.after_request
def after_all_requests(response):
    """
    Closing DB session at the end of request handling
    :param response:
    :return:
    """
    db_session.close_session(thread_id=threading.get_ident())
    return response


@blueprint.route("/timeseries/<int:measure_id>/", methods=['GET'])
def timeseries(measure_id):
    measure_entity = db_session.query(Measure).get(measure_id)
    first_measure_result = db_session.query(MeasureResult).join(MeasureRun).join(Measure).filter(
        MeasureRun.measure_id == measure_id
    ).first()

    measurement_unit = first_measure_result.additional_calculation_data(
            measurement_slug_timeseries_data[measure_entity.equipment.slug]
    )
    measurement_unit = measurement_unit.split(" ")[-1] if measurement_unit else ""

    return render_template(
        'measurements/timeseries.html',
        measure=measure_entity,
        additionalCalculationLabels=json.dumps(LabelMap.get_labels("additional_calculations")),
        measureDataToDraw=measurement_slug_timeseries_data[measure_entity.equipment.slug],
        measureUnitName=measurement_unit
    )


@blueprint.route("/api/additional_calculations/", methods=['GET'])
def api_additional_calculations():
    return jsonify(LabelMap.get_label_value_map('additional_calculations'))  # FIXME: Ez így nem jó, most ki van
                                                                             # kommentelve ahol "használjuk", de ez így nem fut


@blueprint.route("/api/timeseries/<int:measure_id>/", methods=['POST'])
def api_timeseries(measure_id):
    timeseries_params = request.get_json()
    begin = datetime.strptime(timeseries_params['begin'], '%Y-%m-%d %H:%M:%S')
    end = datetime.strptime(timeseries_params['end'], '%Y-%m-%d %H:%M:%S')
    dataset_name = timeseries_params['keys']
    measure_entity = db_session.query(Measure).get(measure_id)  # type: Measure

    q = db_session.query(MeasureResult).join(MeasureRun).join(Measure).filter(*[
        MeasureRun.measure_id == measure_entity.id,
        MeasureRun.start_at >= begin,
        MeasureRun.start_at <= end
    ]).order_by(asc(MeasureResult.created_at))

    app.kernel().app.logger.info(
        'Filtered timeseries for measure[%s:%s] with %s results: %s',
        measure_entity.equipment.slug,
        measure_entity.name,
        q.count(),
        json.dumps(timeseries_params),

    )

    def value(d):
        if measure_entity.equipment.slug == "gps_request":
            return 1 if d == "IGEN" else 0
        return float(d.split(' ')[0])

    datasets = [dict(
            label=LabelMap.get_label('additional_calculations', d),
            type='line',
            fill=False,
            lineTension=0,
            pointRadius=0,
            pointBorderWidth=0,
            borderWidth=1,
            pointBorderColor='transparent',
            pointBackgroundColor='transparent',
            borderColor='rgba(0, 76, 153, 0.9)',
            data=[dict(
                x=datetime.strftime(r.created_at, '%Y-%m-%d %H:%M:%S'),
                y=value(r.additional_calculation_map[d])
            ) for r in q]
        ) for d in dataset_name]

    return jsonify(datasets)


@blueprint.route("/<string:equipment_slug>/api/equipment/")
def api_equipment_detail(equipment_slug):
    """
    JSON endpoint to get equipment model.
    :param equipment_slug:
    :return:
    """
    with RuntimeMeasure() as rm:
        try:

            app.kernel().app.logger.info('api-request equipment-detail for "%s" ...' % equipment_slug)
            equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
            app.kernel().app.logger.info(
                'api-request equipment-detail of "%s" fetched "%s" equipment' % (equipment_slug))

        except BaseException as e:
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify(equipment)


@blueprint.route("/api/<string:equipment_slug>/measures/",
                 defaults=dict(page=1, per_page=10, from_str=None, to_str=None, search_text=None))
def api_measure_index(equipment_slug, page, per_page, from_str, to_str, search_text):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)
    from_str = request.args.get('from_str')
    to_str = request.args.get('to_str')
    search_text = request.args.get('search_text') or ""

    measures = []
    with RuntimeMeasure() as rm:
        try:
            from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
            to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')
            # from_time = datetime.strptime(from_str, '%Y-%m-%d %H:%M:%S')
            # to_time = datetime.strptime(to_str, '%Y-%m-%d %H:%M:%S')

            app.kernel().app.logger.info(
                'api-request measure-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
                    equipment_slug,
                    from_time,
                    to_time,
                    per_page,
                    page
                ))

            equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()

            measure_query = db_session.query(Measure).filter_by(major=True).join(Equipment).filter(
                Equipment.id == equipment.id,
                Measure.name.ilike("%" + search_text + "%")
            ).order_by(asc(Measure.name))

            pagination = Pagination(total_count=measure_query.count(), page=page, per_page=per_page)
            measures = measure_query.paginate(pagination.page, pagination.per_page, False).items

            app.kernel().app.logger.info(
                'api-request measure-index of "%s" fetched %s/%s measures' % (
                    equipment_slug, len(measures), measure_query.count()))

        except BaseException as e:
            traceback.print_exc()
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify([m.to_json(additional_attributes=['configuration'],  # 'run_count', 'schedule_count'],
                              blacklisted_attributes=['config']) for m in measures])


@blueprint.route("/api/measure/configuration/<int:measure_id>/")
def api_measure_configuration(measure_id):
    with RuntimeMeasure() as rm:
        try:
            app.kernel().app.logger.info('api-request measure-detail for "%s" ...' % measure_id)
            measure = db_session.query(Measure).filter(Measure.id == measure_id).one()
            app.kernel().app.logger.info('api-request measure-detail of "%s" fetched "%s" measure' % (measure_id))

        except BaseException as e:
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify(measure.mapped_configuration)


@blueprint.route("/view/measure/configuration/<int:measure_id>/")
def view_measure_configuration(measure_id):
    """
    TODO: kivenni, csak amiatt van benne, mert csak templatekent taroljuk a mertekegysegeket
    :param measure_id:
    :return:
    """
    with RuntimeMeasure() as rm:
        try:
            app.kernel().app.logger.info('api-request measure-detail for "%s" ...' % measure_id)
            measure = db_session.query(Measure).filter(Measure.id == measure_id).one()
            app.kernel().app.logger.info('api-request measure-detail of "%s" fetched "%s" measure' % (measure_id))

        except BaseException as e:
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return render_template_string(
        """
        <table id="configurationTable" class="table table-striped flex" style="width: 100%;">
            <tbody>
                {% include 'measurements/' + equipment.slug + '/config_form_static.html' ignore missing %}
            </tbody>
        </table>
        """,
        equipment=measure.equipment,
        measure_config=measure.mapped_configuration,
        shift_number=99
    )


@blueprint.route("/api/measure/runs/<int:measure_id>/", defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
def api_run_index(measure_id, page, per_page, from_str, to_str):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)
    from_str = request.args.get('from_str')
    to_str = request.args.get('to_str')

    runs = []
    with RuntimeMeasure() as rm:
        try:
            from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
            to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')
            # from_time = datetime.strptime(from_str, '%Y-%m-%d %H:%M:%S')
            # to_time = datetime.strptime(to_str, '%Y-%m-%d %H:%M:%S')

            app.kernel().app.logger.info(
                'api-request run-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
                    measure_id,
                    from_time,
                    to_time,
                    per_page,
                    page
                ))

            filters = [
                MeasureRun.measure_id == measure_id
            ]
            if from_time is not None:
                filters.append(MeasureRun.start_at >= from_time)
            if to_time is not None:
                filters.append(MeasureRun.start_at <= to_time)

            run_query = db_session.query(MeasureRun).filter(*filters).order_by(desc(MeasureRun.start_at))

            pagination = Pagination(total_count=run_query.count(), page=page, per_page=per_page)
            runs = run_query.paginate(pagination.page, pagination.per_page, False).items

            app.kernel().app.logger.info(
                'api-request run-index of "%s" fetched %s/%s runs' % (measure_id, len(runs), run_query.count()))

        except BaseException as e:
            traceback.print_exc()
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify(dict(
        total_count=run_query.count(),
        items=[r.to_json(additional_attributes=['parameters'],
                         blacklisted_attributes=['serialized_parameters']) for r in runs]
    ))


# @blueprint.route("/api/data/segments", methods=['POST'])
@blueprint.route("/api/data/segments/run/<int:run_id>/", methods=['GET'],
                 defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
def api_segments(run_id, page, per_page, from_str, to_str):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)

    run = db_session.query(MeasureRun).get(run_id)  # type: MeasureRun

    # Segmentation(
    #     query=run.frames(
    #         start_timestamp=__str2time(from_str, time_format='%Y-%m-%d %H:%M:%S'),
    #         end_timestamp=__str2time(to_str, time_format='%Y-%m-%d %H:%M:%S'),
    #     )
    # )
    q = run.results_query.order_by(desc(MeasureResult.created_at))

    pagination = Pagination(total_count=q.count(), page=page, per_page=per_page)
    paginated = q.paginate(pagination.page, pagination.per_page, False).items

    segments = [dict(timestamp=datetime.strftime(r.created_at, UI_TIME_FORMAT), result_id=r.id) for r in paginated]
    return jsonify(dict(
        items=segments,
        per_page=per_page,
        page=page,
        total_count=q.count()
    ))


#
# @blueprint.route("/api/data/frames", methods=['POST'])
# @blueprint.route("/api/data/frames/run/<int:run_id>/", methods=['GET'], defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
# def api_frames(run_id, page, per_page, from_str, to_str):
#     pass
#
# @blueprint.route("/api/data/value/<int:offset>", methods=['POST'])
# def api_frame(run_id, page, per_page, from_str, to_str):
#
#     return jsonify(Frame())
#
#
# @blueprint.route("/api/data/visualization/<str:equipment_slug>", methods=['POST'])
# @blueprint.route("/api/data/visualization/<str:equipment_slug>/", methods=['GET'], defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
# def api_frame(run_id, page, per_page, from_str, to_str):
#     return jsonify(Frame())


@blueprint.route("/api/results/", methods=['POST'])
@blueprint.route("/api/data/results/<int:result_id>/", methods=['GET'],
                 defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
def api_result_index(result_id, page, per_page, from_str, to_str):
    if request.method == 'POST':
        page = int(request.args.get('page'))
        per_page = int(request.args.get('per_page'))
        from_str = request.args.get('from_str')
        to_str = request.args.get('to_str')
        measure_id = request.args.get('measure_id')
    else:
        result = db_session.query(MeasureResult).get(result_id)
        return jsonify(result.to_json(
            additional_attributes=[
                'data',
                'visualization_data',
                'additional_calculation',
                'effective_markers',
                'timestamp',
                'ended_at'
            ],
            blacklisted_attributes=[
                'results',
                'chart_data',
                'serialized_additional_calculation',
                'serialized_markers',
                'created_at'
            ]
        ))


# results = []
# with RuntimeMeasure() as rm:
#     try:
#         from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
#         to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')
#         # from_time = datetime.strptime(from_str, '%Y-%m-%d %H:%M:%S')
#         # to_time = datetime.strptime(to_str, '%Y-%m-%d %H:%M:%S')
#
#         app.kernel().app.logger.info(
#             'api-request result-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
#                 run.measure_id,
#                 from_time,
#                 to_time,
#                 per_page,
#                 page
#             ))
#
#         filters = [
#             MeasureRun.measure_id == run.measure_id
#         ]
#         if from_time is not None:
#             filters.append(MeasureResult.created_at >= from_time)
#         if to_time is not None:
#             filters.append(MeasureResult.created_at <= to_time)
#
#         results_query = db_session.query(MeasureResult).join('measure').filter(*filters).order_by(desc(MeasureResult.created_at))
#
#         for r in results_query:
#
#             result = r # type: MeasureResult
#             data = result.segment(from_timestamp=from_time, to_timestamp=to_time, data_key='data')
#
#         pagination = Pagination(total_count=results_query.count(), page=page, per_page=per_page)
#         results = results_query.paginate(pagination.page, pagination.per_page, False).items
#         # measure_service = current_kernel.service(equipment_slug)  # type: MeasureService
#         app.kernel().app.logger.info('api-request result-index of "%s" fetched %s/%s results' % (
#             run.measure_id,
#             len(results),
#             results_query.count()
#         ))
#
#     except BaseException as e:
#         traceback.print_exc()
#         return jsonify(dict(
#             message=str(e)
#         ))
#     finally:
#         rm.log()
# return jsonify(
#     [r.to_json(
#         additional_attributes=['data', 'visualization_data', 'additional_calculation', 'effective_markers', 'timestamp'],
#         blacklisted_attributes=['results', 'chart_data', 'serialized_additional_calculation', 'serialized_markers', 'created_at']
#     ) for r in results])

@blueprint.route("/api/measure/schedules/<int:measure_id>/", defaults=dict(
    page=1,
    per_page=10,
    from_str=None,
    to_str=None
))
def api_schedule_index(measure_id, page, per_page, from_str, to_str):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)
    from_str = request.args.get('from_str')
    to_str = request.args.get('to_str')

    schedules = []
    with RuntimeMeasure() as rm:
        try:
            from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
            to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')
            # from_time = datetime.strptime(from_str, '%Y-%m-%d %H:%M:%S')
            # to_time = datetime.strptime(to_str, '%Y-%m-%d %H:%M:%S')

            app.kernel().app.logger.info(
                'api-request schedule-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
                    measure_id,
                    from_time,
                    to_time,
                    per_page,
                    page
                ))

            schedule_query = db_session.query(Schedule).filter(
                Schedule.measure_id == measure_id,
                Schedule.run_type != Schedule.RUN_TYPE_IMMEDIATE,
            ).order_by(asc(Schedule.created_at))

            pagination = Pagination(total_count=schedule_query.count(), page=page, per_page=per_page)
            schedules = schedule_query.paginate(pagination.page, pagination.per_page, False).items

            app.kernel().app.logger.info('api-request schedule-index of "%s" fetched %s/%s schedules' % (
                measure_id,
                len(schedules),
                schedule_query.count()
            ))

        except BaseException as e:
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify([m.to_json() for m in schedules])


@blueprint.route("/measurements/<string:equipment_slug>/",
                 defaults={'page': 1, 'from_str': None, 'to_str': None, 'opened_measure_id': None,
                           'active_result_page': None},
                 methods=['GET'])
@blueprint.route("/measurements/<string:equipment_slug>/<int:page>",
                 defaults={'from_str': None, 'to_str': None, 'opened_measure_id': None, 'active_result_page': None},
                 methods=['GET'])
@blueprint.route("/measurements/<string:equipment_slug>/<int:page>/<int:active_result_page>",
                 defaults={'from_str': None, 'to_str': None, 'opened_measure_id': None},
                 methods=['GET'])
@blueprint.route("/measurements/<string:equipment_slug>/<int:page>/<int:active_result_page>/<int:opened_measure_id>/",
                 defaults={'from_str': None, 'to_str': None},
                 methods=['GET'])
@blueprint.route(
    "/measurements/<string:equipment_slug>/<int:page>/<int:active_result_page>/<int:opened_measure_id>/<string:from_str>/<string:to_str>",
    defaults={},
    methods=['GET'])
def index(equipment_slug, from_str, to_str, page, opened_measure_id, active_result_page):
    begin_timestamp = datetime.now()

    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()

    from_time = __str2time(from_str)
    to_time = __str2time(to_str)

    """ Értelmetlen időszűrés kezelése, felhasználó értesítése """
    if to_time and from_time and not to_time > from_time:
        ssr_export_alert = {'class': 'alert-warning',
                            'msg': export_date_error_message}
        from_time = datetime.now()
        to_time = from_time - timedelta(days=1)
    else:
        ssr_export_alert = None

    # TODO: modelhez
    total_count = db_session.query(Measure).filter_by(major=True).join(Equipment).filter(
        Equipment.id == equipment.id).count()
    pagination = Pagination(total_count, page, per_page=PER_PAGE)
    if not pagination.is_valid:
        page = 1

    offset = (page - 1) * PER_PAGE
    # TODO: modelhez
    measure_query = db_session.query(Measure) \
        .filter_by(major=True) \
        .join(Equipment).filter(Equipment.id == equipment.id) \
        .order_by(asc(Measure.name))

    measures = measure_query.all()
    all_meas = measures
    measures = measures[offset:offset + PER_PAGE]

    # TODO: Ez itt mit csinál vajon??
    if equipment_slug == 'field_strength_esmb_fft' or equipment_slug == 'frequency_ek_fft':
        for x in measures:
            if equipment_slug == 'field_strength_esmb_fft':
                conf = jsonpickle.decode(x.config)
                if 'esmb_id' in conf:
                    x.esmb_measure = db_session.query(Measure).get(conf['esmb_id'])
            if equipment_slug == 'frequency_ek_fft':
                conf = jsonpickle.decode(x.config)
                if 'ek_id' in conf:
                    x.ek_measure = db_session.query(Measure).get(conf['ek_id'])

    measure_service = current_kernel.service(equipment_slug)  # type: MeasureService

    tmrw = datetime.now() + timedelta(days=1)
    tmrw_midnight = tmrw.replace(hour=0, minute=0, second=0, microsecond=0)

    export_form = ExportForm(
        start_date=from_time if from_str else tmrw_midnight - timedelta(days=1),
        end_date=to_time if to_str else tmrw_midnight
    )

    end_timestamp = datetime.now()

    current_kernel.app.logger.info('index request took %s s for %s result' % (
        (end_timestamp - begin_timestamp).total_seconds(),
        total_count
    ))

    #measurement_model = db_session.query(Measure).get(equipment.id)

    return render_template(
        'measurements/index.html',
        equipment=equipment,
        equipment_slug=equipment_slug,
        que_id=str(equipment.que_id),  # db_session.query(Equipment).get(equipment),
        measures=measures,
        # all_meas=all_meas,
        export_form=export_form,
        page=page,
        opened_measure_id=opened_measure_id,
        from_time=from_time,
        to_time=to_time,
        ssr_export_alert=ssr_export_alert,
        handler_name=measure_service.client_handler_name,
        sched_form=SchedulerForm(),
        # events=db_session.query(EventLog).filter(EventLog.equipment_id == equipment.id).order_by(
        #     desc(EventLog.timestamp)).all(),
        shift_number=measure_service.SHIFT_NUMBER,
        total_count=total_count,
        pagination=pagination,
        today=datetime.today(),
        tomorrow=datetime.today() + timedelta(days=1)
    )


@blueprint.route("/measurement/<string:equipment_slug>/event_log", methods=['GET'])
def event_log(equipment_slug):
    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
    return db_session.query(EventLog).filter(EventLog.equipment_id == equipment.id).order_by(
        desc(EventLog.timestamp)).all()


@blueprint.route("/measurement/resultpage/<string:equipment_slug>/<int:measure_id>/",
                 methods=['GET'])
def result_paginator(equipment_slug, measure_id):
    begin_timestamp = datetime.now()

    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()

    active_result_page = int(request.args.get('active_result_page', 1))

    from_time = __str2time(request.args.get('from_str', None))
    to_time = __str2time(request.args.get('to_str', None))

    # TODO: modelhez
    measure_query = db_session.query(Measure).filter_by(major=True).join(Equipment).filter(
        Equipment.id == equipment.id,
        Measure.id == measure_id
    )
    measure = measure_query.first()

    """ Paginatorok a eredmenyekhez """

    """ A jelenleg aktiv oldal lapozasa, a tobbi a nulladik oldalra """
    active_result_page = 1 if active_result_page is None else active_result_page
    offset_val = (active_result_page - 1) * PER_PAGE

    """ eredmenyek szurese datum alapjan, es csak az adott paginated page szürése """
    all_in_interval = measure.get_measure_runs_by_interval(from_time, to_time)

    total_count = all_in_interval.count() if from_time and to_time else len(all_in_interval)

    paginated_runs = all_in_interval[offset_val:offset_val + PER_PAGE]

    paginator = Pagination(total_count, active_result_page, PER_PAGE)

    end_timestamp = datetime.now()

    current_kernel.app.logger.info('result_paginator request took %s s for %s result' % (
        (end_timestamp - begin_timestamp).total_seconds(),
        total_count
    ))

    return render_template('partials/measurements/index/ajax_templates/result_page.html',
                           measure=measure,
                           equipment=equipment,
                           paginated_runs=paginated_runs,
                           paginator=paginator,
                           num_of_meas_runs=total_count)


@blueprint.route("/measurement/<string:equipment_slug>/delete/<int:measure_id>", methods=['DELETE', 'GET'])
def main_delete_measurement(equipment_slug, measure_id):
    FAST_MODE = True  # Ideiglenes
    try:
        current_kernel.app.logger.warning("Measure %s-%s delete ..." % (
            equipment_slug,
            measure_id,
        ))

        measure = db_session.query(Measure).get(measure_id)
        equipment_name = measure.equipment.name
        measure_name = measure.name

        # Futo jobok torlese a scheduler queue-kbol.
        # jobs = db_session.query(Schedule).join(Schedule.job).filter(Schedule.measure_id == measure_id).all()
        # [Scheduler().dequeue_job(job.job_id) for job in jobs]

        # A meres definicio torlese

        def delete_results(run_id, run_count=0, currently_deleted_count=0):
            """
            Worker task function to delete measure-run with meaure-results
            :param run_id: Measure-run id
            :return:
            """
            with app.kernel().app.app_context():

                try:
                    results = db_session.query(MeasureResult).filter(MeasureResult.measure_run_id == run_id)

                    current_kernel.app.logger.info('delete measure-run[%s][%s] results (%s pcs)' % (
                        measure_id,
                        run_id,
                        results.count()
                    ))
                    results.delete()

                    run = db_session.query(MeasureRun).filter(MeasureRun.id == run_id)
                    start_at = run.first().start_at
                    run.delete()

                    db_session.commit()

                    db_session.close_session(thread_id=threading.get_ident())

                    deleted = 1 + currently_deleted_count

                    socket.emit("measure_delete_state", dict(
                        measure_id=measure_id,
                        message='%s törlése ...' % (
                            datetime.strftime(start_at, '%Y-%m-%d %H:%M:%S'),
                        ),
                        deleted=deleted,
                        runs=run_count,
                        uncompleted=True
                    ))

                except BaseException as e:
                    app.kernel().app.logger.error(str(e))
                    traceback.print_exc()
                    deleted = currently_deleted_count

        def delete_measurement():
            with app.kernel().app.app_context():
                try:
                    begin_ts = datetime.now()

                    runs = db_session.query(MeasureRun).filter(MeasureRun.measure_id == measure_id)
                    number_of_runs = runs.count()

                    socket.emit("measure_delete_state", dict(
                        measure_id=measure_id,
                        message='Mérés törlése ...',
                        deleted=0,
                        runs=number_of_runs,
                        uncompleted=True
                    ))

                    if FAST_MODE:
                        socket.emit("measure_delete_state", dict(
                            measure_id=measure_id,
                            message='Törlés folyamatban',
                            deleted=0,
                            runs=100,
                            uncompleted=True
                        ))
                        db_session.execute("""
                            ALTER TABLE measure_results DISABLE TRIGGER ALL;
                            
                            DELETE FROM
                             measure_results
                            WHERE
                             measure_results.id IN (
                            SELECT 
                                measure_results.id
                            FROM 
                                measure_results, 
                                measure_runs
                            WHERE 
                                measure_runs.id = measure_results.measure_run_id AND measure_runs.measure_id = :measure_id
                            );
                            
                            ALTER TABLE measure_results ENABLE TRIGGER ALL;
                        """, dict(measure_id=measure_id))
                        db_session.commit()
                        socket.emit("measure_delete_state", dict(
                            measure_id=measure_id,
                            message='Eredmények törölve',
                            deleted=50,
                            runs=100,
                            uncompleted=True
                        ))

                        db_session.execute("""
                            ALTER TABLE measure_runs DISABLE TRIGGER ALL;

                            DELETE FROM measure_runs WHERE id IN (
                                SELECT
                                    id
                                FROM
                                    measure_runs
                                WHERE measure_id=:measure_id
                             );
                            
                            ALTER TABLE measure_runs ENABLE TRIGGER ALL;
                        """, dict(measure_id=measure_id))
                        db_session.commit()
                        socket.emit("measure_delete_state", dict(
                            measure_id=measure_id,
                            message='Futások törölve törölve',
                            deleted=70,
                            runs=100,
                            uncompleted=True
                        ))
                    else:
                        pool = eventlet.GreenPool(size=app.kernel().app.config['DELETE_WORKERS'])
                        i = 0
                        for run in runs:
                            pool.spawn(delete_results, run.id, number_of_runs, i)
                            i += 1
                        pool.waitall()

                    current_kernel.app.logger.info('delete %s measure-runs' % number_of_runs)

                    socket.emit("measure_delete_state", dict(
                        measure_id=measure_id,
                        message='"Mérés törölve',
                        deleted=number_of_runs,
                        runs=number_of_runs,
                        uncompleted=False
                    ))

                    measure = MeasureFactory.delete(measure_id)
                    end_ts = datetime.now()
                    current_kernel.app.logger.warning("Measure id=%s, name=%s deleted (took %s seconds)." % (
                        measure.id,
                        measure.name,
                        (end_ts - begin_ts).total_seconds()
                    ))

                except BaseException as e:
                    app.kernel().app.logger.error(str(e))
                    traceback.print_exc()

        threading.Thread(target=delete_measurement).start()
        # return redirect(url_for('measurements.measurements.index', equipment_slug=equipment_slug))
        # return redirect(url_for('measurements.measurements.api_measure_index', equipment_slug=equipment_slug))
        return jsonify(dict(
            measure_id=measure_id
        ))

    except BaseException as e:
        traceback.print_exc()
        app.kernel().app.logger.error(str(e))
        raise e


@blueprint.route("/measurement/<string:equipment_slug>/create", methods=['GET'])
def main_create_measurement(equipment_slug):
    print('begin to make form with inst:' + str(equipment_slug))
    current_kernel.app.logger.info("Measurement '%s' create GET ..." % equipment_slug)
    measure_service = current_kernel.service(equipment_slug)  # type: Measure
    form_factory = current_kernel.service(equipment_slug + '_form_factory')
    sched_form = SchedulerForm()
    form = form_factory.create_form(data={'name': '%s' % datetime.now().strftime('%Y%m%d%H%M')})
    forms = generate_forms(measure_service)

    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()

    #measurement_model = db_session.query(Measure).get(equipment.id)

    current_kernel.app.logger.info('Main form data: %s' % form.data)

    return render_template(
        "measurements/edit.html",
        que_id=str(equipment.que_id),
        handler_name=measure_service.client_handler_name,
        equipment=measure_service.equipment_db,
        sched_form=sched_form,
        form=form,
        service=measure_service,
        measure=Measure(),
        today=datetime.today(),
        tomorrow=datetime.today() + timedelta(days=1),
        **forms)


@blueprint.route("/measurement/<string:equipment_slug>/edit/<int:measure_id>", methods=['GET'])
def main_modify_measurement(equipment_slug, measure_id):
    current_kernel.app.logger.info("Measurement '%s' edit GET ..." % equipment_slug)
    measure_service = current_kernel.service(equipment_slug)  # type: Measure
    form_factory = current_kernel.service(equipment_slug + '_form_factory')
    sched_form = SchedulerForm()

    measurement_model = db_session.query(Measure).get(measure_id)
    model = jsonpickle.decode(measurement_model.config)
    model['name'] = measurement_model.name
    form = form_factory.create_form(data=model)
    forms = generate_forms(measure_service, initial=initialize_persisted_data(measure_service, measure_id))

    apply_relations_to_form(measure_service, form, model)

    current_kernel.app.logger.info('Measurement %s form data: %s' % (measurement_model.id, form.data))

    return render_template(
        "measurements/edit.html",
        handler_name=measure_service.client_handler_name,
        equipment=db_session.query(Equipment).get(measurement_model.equipment_id),
        sched_form=sched_form,
        que_id=str(db_session.query(Equipment).get(measurement_model.equipment_id).que_id),
        form=form,
        service=measure_service,
        measure=measurement_model,
        config=model,
        today=datetime.today(),
        tomorrow=datetime.today() + timedelta(days=1),
        **forms)


@blueprint.route("/job/kill/<int:que_id>/<int:schedule_id>", methods=['POST', 'GET'])
def kill_measurement_job(que_id, schedule_id):
    """
    This endpoint is used by the "Leállítás" button on the QueueWidget.
    :param que_id:
    :param schedule_id:
    :return: JSON response alert box.
    """
    try:
        queue_handler = app.kernel().service('queue_handler_' + str(que_id))  # type: QueueHandler
        queue_handler.remove_job(schedule_id=schedule_id)

        return jsonify({
            'msg_class': "alert-success",
            'message': 'Mérési feladat %s kilőve' % schedule_id
        })
    except BaseException as e:
        return jsonify({
            'msg_class': "alert-danger",
            'message': str(e)
        })


@blueprint.route("/measurement/apply", methods=['POST'])
def main_apply_measurement_changes():
    """
    Create new measurement at POST, get new view for GET
    :param equipment_slug:
    :return:
    """

    equipment_slug = request.form['equipment_slug']
    equipment = db_session.query(Equipment).filter_by(slug=equipment_slug).one_or_none()


    # Get the measurement service intance from kernel
    measure_service = current_kernel.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.create_get'):
        current_kernel.app.logger.info("Measurement '%s' module controller contains create_get." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.edit'))
    else:

        # Get the factory for the form
        form_factory = current_kernel.service(equipment_slug + '_form_factory')
        # Create empty form
        form = form_factory.create_form()
        # Create empty form for all related equipment
        forms = generate_forms(measure_service)
        # Create scheduler form

        current_kernel.app.logger.info("Measurement '%s' action[%s] ..." % (equipment_slug, request.form['action']))

        if validate_forms(forms) and form.validate():

            # If the user not have permission to modify then show 403
            if not app.all_modify_permission.can() and not app.EquipmentModifyNeed(str(equipment.id)):
                current_kernel.app.logger.info(
                    "Current user no permission to modify '%s' measurement." % equipment_slug)
                return jsonify({'status': 1, 'message': save_permission_fail_message})

            if request.form['action'] == 'create':
                try:
                    form_data_with_foreign_keys = create_related_forms(measure_service, form, forms)
                    current_kernel.app.logger.warning('Form[%s] data with related equipment keys: %s' % (
                        measure_service.name, json.dumps(form_data_with_foreign_keys, indent=4, sort_keys=True)))

                    # Save configuration to database
                    measure = MeasureFactory.create_and_save(
                        form.data['name'],
                        form_data_with_foreign_keys,
                        measure_service.equipment_db.id,
                        form.data[measure_service.time_key] + 9  # TODO: recheck, ez mi?
                    )

                    current_kernel.app.logger.warning("Measurement '%s' saved successfully." % equipment_slug)
                    return jsonify({
                        'link': url_for(
                            'measurements.measurements.main_modify_measurement',
                            equipment_slug=equipment_slug,
                            measure_id=measure.id)})

                except Exception as e:
                    current_kernel.app.logger.error(str(e))
                    current_kernel.app.logger.warning("Measurement '%s' creation failed." % equipment_slug)
                    return jsonify(merge_errors(
                        main_form=form,
                        forms=forms,
                        msg=str(e)
                    ))

            if request.form['action'] == 'save' or request.form['action'] == 'start':
                try:
                    form_data_with_foreign_keys = persist_related_forms(
                        measure_service=measure_service,
                        form=form,
                        forms=forms)
                    current_kernel.app.logger.warning('Form[%s] data with related equipment keys: %s' % (
                        measure_service.name,
                        json.dumps(form_data_with_foreign_keys, indent=4, sort_keys=True)
                    ))

                    # Save configuration to database
                    measure = MeasureFactory.edit_and_save(
                        form.data['name'] if form.data['name'] is not None else str(datetime.now()),
                        form_data_with_foreign_keys,
                        measure_service.equipment_db.id,
                        form.data[measure_service.time_key] + 9,  # TODO: recheck, ez mi?
                        id=request.form['measure_id']
                    )


                except Exception as e:
                    current_kernel.app.logger.error(str(e))
                    current_kernel.app.logger.info(traceback.print_exc())
                    current_kernel.app.logger.warning("Measurement '%s' save failed." % equipment_slug)
                    return jsonify(merge_errors(
                        main_form=form,
                        forms=forms,
                        msg=str(e)
                    ))

                current_kernel.app.logger.warning("Measurement '%s' saved successfully." % equipment_slug)
            if request.form['action'] == 'start':
                try:
                    current_kernel.app.logger.info(
                        "Try schedule '%s' measurement immediately ..." % equipment_slug)
                    measure_service.schedule_immediately(measure)
                    # else:
                    return jsonify({'status': 1, 'message': scheduled_success_message})
                except MeasureException as e:
                    current_kernel.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)
                    return jsonify({"errors": {'global': e.args[0]}})
                except DisableFunctionException as de:
                    current_kernel.app.logger.warning(str(de))
                    return jsonify({"errors": {'global': de.args[0]}})

            if request.form['action'] == 'delete':
                try:
                    # Save configuration to database
                    deleted_measurement = MeasureFactory.delete(request.form['measure_id'])

                    current_kernel.app.logger.warning("Measurement '%s' deleted successfully." % equipment_slug)
                    # return jsonify({'status': 1, 'message': save_success_message})
                    #     return jsonify({'status': 1, 'message': delete_success_message})
                    return jsonify({'link': url_for('measurements.measurements.index', equipment_slug=equipment_slug)})
                except Exception as e:
                    current_kernel.app.logger.error(str(e))
                    current_kernel.app.logger.warning("Measurement '%s' sheduling failed." % equipment_slug)

                    return jsonify({'errors': {'global': delete_fail_message}})

            return jsonify({'status': 1, 'message': save_success_message})
        else:
            e = merge_errors(
                main_form=form,
                forms=forms
            )
            error_data = jsonify(e)
            current_kernel.app.logger.warning("Measurement '%s' is not valid: %s" % (equipment_slug, e))
            return error_data


@blueprint.route("/measurement/<string:equipment_slug>/schedule", methods=['POST'])
def main_schedule_measurement(equipment_slug):
    application = app.kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.schedule'):
        application.app.logger.info("Measurement '%s' module controller contains schedule." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.schedule'))
    else:
        try:
            if app.kernel().app.config['DISABLE_SCHEDULER'] == True or app.kernel().app.config[
                'DISABLE_MEASURE'] == True:
                raise DisableFunctionException()

            measure = db_session.query(Measure).get(request.form['measure_id'])

            # TODO: A frontend ellenőrzést átírni, hogy a backend-et használja!
            sched_form = SchedulerForm()
            if not sched_form.validate():
                return jsonify({
                    "errors": sched_form.errors
                })

            sched_forms = generate_scheduler_forms(measure_service=measure_service)

            scheduler = Scheduler()
            scheduler.set_measure(measure)
            # scheduler.get_schedule(measure)
            scheduler.set_measure_time(measure.run_time)
            scheduler.set_schedule_data(sched_form.data)

            schedule_related_forms(
                measure_service=measure_service,
                measure_entity=measure,
                form=sched_form,
                forms=sched_forms)

            if not scheduler.validate():
                return jsonify({"errors": scheduler.errors})

            scheduler.schedule()

            return jsonify({'status': 1, 'message': 'Mérés sikeresen mentve és ütemezve.'})
        except PersistenceException as e:
            current_kernel.app.logger.error(str(e))
            current_kernel.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)

            return jsonify({'errors': {'global': str(e)}})
        except DisableFunctionException as de:
            current_kernel.app.logger.warning(str(de))
            return jsonify({"errors": {'global': de.args[0]}})


@blueprint.route("/measurement/<string:equipment_slug>/validate", methods=['POST'])
def main_validate_measurement(equipment_slug):
    application = app.kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.validate'):
        application.app.logger.info("Measurement '%s' module controller contains validate." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.validate'))
    else:

        # Get the factory for the form
        form_factory = application.service(equipment_slug + '_form_factory')
        # Create empty form
        form = form_factory.create_form()
        if not form.validate():
            return jsonify({"errors": form.errors})
        else:
            return jsonify({"status": 1})


@blueprint.route("/markers/<int:result_id>", methods=['GET', 'POST'])
def markers(result_id):
    """
    List markers of the MeasureResult on GET, save markers on POST.
    :param result_id: Id of the containing MeasureResult
    :return: JSON list of markers points.
    """

    measure_result = db_session.query(MeasureResult).get(result_id)

    if request.method == 'POST':
        if app.kernel().app.config['DISABLE_UI_EDIT']:
            app.kernel().app.logger.warning('User interface is disabled')
            return jsonify({"errors": {'global': 'A felhasználói felület csak olvasható módban fut.'}}), 403
        else:
            measure_result.markers = request.json
            app.kernel().app.logger.warning(
                'Save markers to measure-result[%s]: %s' % (measure_result.id, measure_result.markers))
            db_session.add(measure_result)
            db_session.commit()
            return jsonify(measure_result.effective_markers)
    else:
        return jsonify(measure_result.effective_markers)


@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>",
    defaults=dict(
        page=1,
        window=None
    ),
    methods=['GET'])
@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>/page/<int:page>",
    defaults=dict(
        window=None
    ),
    methods=['GET'])
@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>",
    defaults=dict(
        from_str=None,
        to_str=None,
        page=1,
        window=None
    ),
    methods=['GET'])
def results(equipment_slug, run_id, from_str, to_str, page, window):
    # window = request.json['window']
    begin_timestamp = datetime.now()
    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
    measure_run = db_session.query(MeasureRun).get(run_id)
    # Get the measurement service intance from kernel
    measure_service = app.kernel().service(equipment_slug)  # type: Measure

    exporter = SingleMeasurementExporter(
        measure_run=measure_run,
        equipment=equipment,
        workstation=app.kernel().workstation)
    exports = exporter.get_exports_list()
    json_conf = measure_run.measure.config

    from_time = __str2time(from_str)
    to_time = __str2time(to_str)
    if to_time is None or from_time is None:
        min_time = db_session.query(func.min(MeasureResult.created_at)).filter(
            MeasureResult.measure_run_id == measure_run.id).scalar()
        from_time = min_time if min_time is not None else datetime.now() - timedelta(hours=24)
        to_time = min_time + timedelta(hours=24) if min_time is not None else datetime.now()
        from_param = _datetime(from_time, '%Y-%m-%d_%H:%M:%S')
        to_param = _datetime(to_time, '%Y-%m-%d_%H:%M:%S')
        return redirect(url_for('measurements.measurements.results', \
                                equipment_slug=equipment.slug, run_id=measure_run.id, \
                                from_str=from_param, to_str=to_param))

    query_filter = [
        MeasureResult.measure_run_id == measure_run.id,
        MeasureResult.created_at > from_time,
        MeasureResult.created_at < to_time
    ]
    total_count = db_session.query(func.count(MeasureResult.id)) \
        .filter(*query_filter).scalar()

    pagination = Pagination(total_count, page, PER_PAGE)
    if pagination.is_valid:
        offset = (page - 1) * PER_PAGE
        measure_query = db_session.query(MeasureResult) \
            .filter(*query_filter) \
            .order_by(desc(MeasureResult.created_at)) \
            .limit(PER_PAGE).offset(offset)

        measure_results = measure_query.all()
    else:
        measure_results = None

    measure_service.resolve_minor_configurations(measure_run)

    end_timestamp = datetime.now()
    presentation_charts = measure_service.presentation

    return render_template(
        'measurements/results.html',
        measure_run=measure_run,
        measure=measure_run.measure,
        result_name=measure_service.client_result_name,
        measure_config=LabelMap.get_label_value_map(equipment.slug, measure_run.measure.configuration),
        measure_results=measure_results,
        pagination=pagination,
        exports=exports,
        json_conf=json_conf,
        shift_number=measure_service.SHIFT_NUMBER,
        origin=url_for('measurements.measurements.index', equipment_slug=equipment_slug),
        from_time=from_time,
        to_time=to_time,
        presentation_charts=presentation_charts
    )


@blueprint.route("/measurements/<string:equipment_slug>/result/delete/<int:run_id>", methods=['DELETE'])
def delete_run(equipment_slug, run_id):
    try:
        current_kernel.app.logger.warning("Measure-run %s-%s delete ..." % (
            equipment_slug,
            run_id,
        ))
        begin_ts = datetime.now()
        run = db_session.query(MeasureRun).get(run_id)

        run_measure_name = run.measure.name
        run_start_at = run.start_at

        db_session.delete(run)
        db_session.commit()

        end_ts = datetime.now()
        current_kernel.app.logger.warning("Measure-run id=%s, start=%s deleted (took %s seconds)." % (
            run.id,
            run.start_at,
            (end_ts - begin_ts).total_seconds()
        ))
        return jsonify(dict(message='Mérési futás %s-%s sikeresen törölve.' % (
            datetime.strftime(run_start_at, UI_TIME_FORMAT),
            run_measure_name
        )))
        # return redirect(url_for('measurements.measurements.index', equipment_slug=equipment_slug))
    except BaseException as e:
        return jsonify(dict(errors={'global': e.args[0]})), 500


UI_TIME_FORMAT = '%Y-%m-%d %H:%M:%S'


@blueprint.route("/measurements/export/cancel", methods=['POST'])
def cancel_export():
    try:
        process_id = request.json['process_id']
        return make_response(jsonify(dict(
            process_id=process_id,
            result='ok'
        )))

    except BaseException as e:

        return make_response(jsonify(dict(
            message=str(e),
            result='failed'
        )))


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export", methods=['POST'])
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
        workstation=app.kernel().workstation
    )

    meas_export.run()

    stop_timestamp = datetime.now()
    delta_time = (stop_timestamp - start_timestamp).total_seconds()
    app.kernel().app.logger.warning('Export %s-%s took %s s' % (equipment_slug, run_id, delta_time))

    return meas_export.download_response()


@blueprint.route("/measurements/<string:equipment_slug>/export_batch", methods=['POST'])
def export_batch(equipment_slug):
    start_timestamp = datetime.now()
    export_response = None
    try:

        batch_date = datetime.now().strftime('%Y_%m_%d_%H_%M_%S')
        request_json = request.get_json(silent=True)

        from_time = __str2time(request_json['from_str'], '%Y-%m-%d %H:%M:%S')
        to_time = __str2time(request_json['to_str'], '%Y-%m-%d %H:%M:%S')

        equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()

        measure_seq = request_json['checkbox_states']

        current_kernel.socketio.emit("export_state", dict(
            text_log='%d darab mérés kijelölve exportra' % len(measure_seq),
        ))
        current_kernel.app.logger.info('Selected measurement ids: %s' % measure_seq)

        generate_images = request_json['generate_images']
        concat_measures = request_json['concat_measures']
        filter_to_filename = request_json['filter_to_filename']

        try:
            if concat_measures:
                meas_export = MergedMeasurementExporter(
                    measure_seq=measure_seq,
                    equipment=equipment,
                    from_time=from_time,
                    to_time=to_time,
                    workstation=app.kernel().workstation,
                    with_images=generate_images,
                    filter_to_filename=filter_to_filename,
                )
            else:
                meas_export = BatchMeasurementExporter(
                    measure_seq=measure_seq,
                    equipment=equipment,
                    from_time=from_time,
                    to_time=to_time,
                    workstation=app.kernel().workstation,
                    with_images=generate_images,
                    filter_to_filename=filter_to_filename,
                )
        except BaseException as huhu:
            traceback.print_exc()
            current_kernel.app.logger.error(huhu)
            raise huhu
        finally:
            meas_export.run()

            export_response = meas_export.download_response()

        @after_this_request
        def cleanup(response_after):
            meas_export.clean_up()
            return response_after

    except ExportException as fnfe:
        app.kernel().app.logger.warning(fnfe)
        export_response = make_response(jsonify(dict(message=str(fnfe))), 501)
    finally:
        stop_timestamp = datetime.now()
        delta_time = (stop_timestamp - start_timestamp).total_seconds()
        app.kernel().app.logger.warning('Export %s-%s took %s s' % (from_time, to_time, delta_time))

        return export_response


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download/<string:file_name>",
                 methods=['GET'])
def download_export(equipment_slug, run_id, file_name):
    file_path = os.path.join(current_kernel.app.config['EXPORT_FOLDER'], str(run_id), file_name)
    return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download_zipped/<string:file_name>",
                 methods=['GET'])
def download_export_zipped(equipment_slug, run_id, file_name):
    file_path = os.path.join(current_kernel.app.config['EXPORT_FOLDER'], str(run_id), file_name)
    zip_file_name = file_path.replace(".csv", ".zip")
    return send_file(os.path.realpath(zip_file_name), mimetype='text/plain', as_attachment=True)


@blueprint.route("/measurements/<int:measurement_id>/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule_measurement(measurement_id):
    print("schedule meas with", measurement_id)
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    measure = db_session.query(Measure).get(measurement_id)
    measure_config = jsonpickle.decode(measure.config)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})


# TODO: ezt a részt újraírni+ kideírteni hogy a kliens oldalon hogyan fut le az egész,megkeresni a pontos kódot,bemásolni/post request írása kliens oldalon
@blueprint.route("/measurements/<int:measurement_id>/schedule_now", methods=['POST'])
def schedule_measurement_now(measurement_id):
    measure = db_session.query(Measure).filter_by(id=measurement_id).one_or_none()

    if not app.all_schedule_permission.can() and not app.EquipmentModifyNeed(str(measure.equipment_id)):
        abort(403)
    else:
        measure = db_session.query(Measure).get(measurement_id)
        measure_config = jsonpickle.decode(measure.config)

        scheduler = Scheduler()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data(
            {'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S') + timedelta(
                seconds=5),
             'type': 'date'})

    try:
        scheduler.schedule()
    except MeasureException as e:
        return jsonify({"errors": {'global': e.args[0]}})

    return jsonify({'status': 1, 'message': 'Sikeresen elmentve.'})


@blueprint.route("/measurements/<measure_id>/schedule", methods=['GET'])
@app.all_schedule_permission.require()
def measurement_schedules(measure_id):
    schedules = db_session.query(Schedule).filter(Schedule.measure_id == measure_id).all()
    return jsonify({'schedules': schedules})


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_conf", methods=['GET'])
def get_conf(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    json_conf = measure_run.measure.config
    return jsonify(json_conf)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_keys", methods=['GET'])
def get_keys(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    measure_keys = db_session.query(MeasureResult).filter(MeasureResult.measure_run_id == measure_run.id).all()
    return jsonify(measure_keys)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_size", methods=['GET'])
def get_size(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    total_count = db_session.query(func.count(MeasureResult.id)).filter(
        MeasureResult.measure_run_id == measure_run.id).scalar()
    return jsonify(total_count)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_result/<int:begin>/<int:end>",
                 methods=['GET'])
def get_result(equipment_slug, run_id, begin, end):
    measure_run = db_session.query(MeasureRun).get(run_id)
    limit = end - begin
    measure_query = db_session.query(MeasureResult) \
        .filter(MeasureResult.measure_run_id == measure_run.id) \
        .order_by(desc(MeasureResult.created_at)) \
        .limit(limit).offset(begin)

    measure_results = measure_query.all()
    return jsonify(measure_results)


def merge_errors(main_form, forms, msg=None):
    """
    """
    merge = lambda x, y: {**x, **y}
    accumulator = dict()
    for key in forms.keys():
        # Merge reated form
        accumulator = merge(accumulator, forms[key].errors)
    # Merge main form to errors
    accumulator = merge(accumulator, main_form.errors)
    if msg is not None:
        accumulator['global'] = msg
    return {
        'errors': accumulator
    }


def generate_forms(measure_service, forms=dict(), initial=None):
    """
    Generate forms which attached to the frontend measurement
    :param measure_service: Service of the measurement
    :param forms: Dictionary of related forms
    :return:
    """
    current_kernel.app.logger.info(
        'Generate forms for measurement %s, with initial data: %s' % (measure_service.name, initial))
    related_form_factories = measure_service.get_related_form_factories()
    related_equipments = measure_service.get_related_services()
    print('rel eqs:' + str(related_equipments))
    if related_equipments is not None:
        for eq_name in related_equipments:
            if initial is not None and eq_name in initial:
                forms[eq_name] = related_form_factories[eq_name].create_form(data=initial[eq_name])
            else:
                forms[eq_name] = related_form_factories[eq_name].create_form()
    print('act ral eq form:' + str(forms))
    return forms


def generate_scheduler_forms(measure_service, forms=dict(), initial=None):
    """
    Generate forms which attached to the frontend measurement
    :param measure_service: Service of the measurement
    :param forms: Dictionary of related forms
    :return:
    """
    current_kernel.app.logger.info(
        'Generate forms for measurement %s, with initial data: %s' % (measure_service.name, initial))
    # related_form_factories = measure_service.get_related_form_factories()
    related_equipments = measure_service.get_related_services()
    if related_equipments is not None:
        for eq_name in related_equipments:
            if initial is not None and eq_name in initial:
                forms[eq_name] = SchedulerForm(data=initial[eq_name])
            else:
                forms[eq_name] = SchedulerForm()
    return forms


def validate_forms(forms=dict()):
    """
    Validate forms
    :param forms: Dictionary of related forms
    :return:
    """
    for key in forms.keys():
        is_valid = forms[key].validate()
        if not is_valid:
            return False
    return True


def apply_relations_to_form(measure_service, form, config):
    form_data_with_foreign_keys = form.data

    if measure_service.related_equipments is not None:
        for eq_name in measure_service.related_equipments.keys():
            fk = measure_service.get_related_measure_foreign_key(eq_name)
            form_data_with_foreign_keys[fk] = config[fk]
    return form_data_with_foreign_keys


def create_related_forms(measure_service, form, forms=dict()):
    form_data_with_foreign_keys = form.data

    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:
        for eq_name in measure_service.related_equipments.keys():
            current_kernel.app.logger.info(
                'Measurement relation to "%s" trying to persist: %s' % (eq_name, forms[eq_name].data))

            related_measure = MeasureFactory.create_and_save(
                MINOR_MEASUREMENT_NAME % form.data['name'],
                forms[eq_name].data,
                related_equipment_services[eq_name].equipment_db.id,
                int(forms[eq_name].data[related_equipment_services[eq_name].time_key]) + 5,
                major=False)
            form_data_with_foreign_keys[
                measure_service.get_related_measure_foreign_key(eq_name)] = related_measure.id

            current_kernel.app.logger.info('Related measurement "%s" saved.' % eq_name)
    else:
        current_kernel.app.logger.info('No equipment relations')
    return form_data_with_foreign_keys


def persist_related_forms(measure_service, form, forms=dict()):
    form_data_with_foreign_keys = form.data

    current_kernel.app.logger.info('Measurement "%s" form data: %s' % (measure_service.name, form.data))
    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:

        for eq_name in measure_service.related_equipments.keys():
            current_kernel.app.logger.info(
                'Measurement relation to "%s" trying to persist: %s' % (eq_name, forms[eq_name].data))
            related_measure = MeasureFactory.edit_and_save(
                MINOR_MEASUREMENT_NAME % form.data['name'],
                forms[eq_name].data,
                related_equipment_services[eq_name].equipment_db.id,
                int(forms[eq_name].data[related_equipment_services[eq_name].time_key]) + 5,
                id=form.data[measure_service.related_equipments[eq_name]],
                major=False)
            form_data_with_foreign_keys[measure_service.get_related_measure_foreign_key(eq_name)] = related_measure.id

            current_kernel.app.logger.info('Related measurement "%s" saved.' % eq_name)
    else:
        current_kernel.app.logger.info('No equipment relations')
    return form_data_with_foreign_keys


def schedule_related_forms(measure_service, measure_entity: Measure, form, forms=dict()):
    # form_data_with_foreign_keys = form.data
    current_kernel.app.logger.info('Measurement "%s" scheduler form data: %s' % (
        measure_service.name,
        form.data if hasattr(form, 'data') else form
    ))
    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:
        related_measurement_map = measure_entity.related_measurements_map

        for eq_name in measure_service.related_equipments.keys():
            current_kernel.app.logger.info(
                'Measurement relation to "%s" trying to schedule: %s' % (eq_name, forms[eq_name].data))

            related_measurement_enitity = related_measurement_map[eq_name]

            scheduler = Scheduler()
            scheduler.set_measure(related_measurement_enitity)
            scheduler.set_measure_time(
                related_measurement_enitity.run_time)  # TODO mérés időtartamának számítása / becslése
            scheduler.set_schedule_data(forms[eq_name].data)

            scheduler.schedule()

            current_kernel.app.logger.info('Related measurement "%s" scheduled.' % eq_name)
    else:
        current_kernel.app.logger.info('No equipment relations')


def initialize_persisted_data(measure_service, measure_id):
    measurement_model = db_session.query(Measure).get(measure_id)
    config = jsonpickle.decode(measurement_model.config)

    current_kernel.app.logger.info('Load measurement[%s] config: %s' % (measurement_model.id, measurement_model.config))
    current_kernel.app.logger.info(
        'Measurement %s relations: %s' % (measure_service.name, measure_service.related_equipments))

    related_measurement_map = dict()
    initial_data = dict()
    if measure_service.related_equipments is not None:

        for eq_name in measure_service.related_equipments.keys():
            print('related eq:' + str(eq_name))
            initial_data[eq_name] = jsonpickle.decode(
                db_session.query(Measure).get(config[measure_service.related_equipments[eq_name]]).config)
    return initial_data


def initialize_running_data(measure_service):
    initial_data = dict()
    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:
        for eq_name in measure_service.related_equipments.keys():
            initial_data[eq_name] = related_equipment_services[eq_name].config
    return initial_data


# this method required only the Narda measure
@blueprint.route('/get_k_factor', methods=['POST'])
def get_narda_k_factor():
    antenna_id = request.form['antenna']
    k_fact = db_session.query(Antenna).get(antenna_id).k_factor
    return json.dumps({'k_factor': k_fact})
