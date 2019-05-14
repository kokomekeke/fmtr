from apscheduler.jobstores.base import JobLookupError

import os.path
import jsonpickle
from flask import render_template
from flask import Blueprint
from flask import request
from flask import flash
from flask import redirect
from flask import url_for
from flask import send_file
from flask import jsonify
from datetime import datetime
from datetime import timedelta
from datetime import time as datetime_time
from sqlalchemy import func, desc
from app.label_map import LabelMap

from app.models import (
    ScheduledJob,
    Measure,
    MeasureRun,
    MeasureResult,
    db_session
)

import app
from app.pagination import Pagination
from app.schedule_manager import ScheduleManager
from app.forms.scheduler_form import SchedulerForm
from app.forms.export_form import ExportForm
from app.exporters.base_measurement import SingleMeasurementExporter
from flask_sqlalchemy import event
from sqlalchemy import asc
from app.models import Schedule
from app.utils import __str2time

from app.exceptions import ApplicationException

PER_PAGE = 20

blueprint = Blueprint(
    'schedule',
    __name__,
    template_folder='../templates'
)

kernel = app.kernel()


@blueprint.route('/api/schedules')
def schedules_api():
    """
    # TODO: make it adjustable
    Loading schedules in a 1 hour window
    :return: upcoming schedules in JSON format response
    """
    from_time = datetime.now()
    to_time = (datetime.now() + timedelta(hours=1))  # Adding 1 hour window

    schedules = Schedule.filtered_schedules_table_data(from_time, to_time)

    return jsonify([schedule.to_json() for schedule in schedules])


@blueprint.route("/api/schedules2", defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
def api_schedule_index(measure_id, page, per_page, from_str, to_str):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)
    from_str = request.args.get('from_str')
    to_str = request.args.get('to_str')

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
            )
        )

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
    return jsonify([m.to_json() for m in schedules])


@event.listens_for(Schedule, 'after_update')
def receive_(mapper, connection, target):
    print("listens for after update")


@blueprint.route('/schedules/', defaults={'from_str': None,
                                          'to_str': None})
@blueprint.route('/schedules/fiter_by_date/<string:from_str>/<string:to_str>')
def index(from_str, to_str):
    if not from_str and not to_str:
        from_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        to_time = (datetime.now() + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        from_time = __str2time(from_str)
        to_time = __str2time(to_str)

    schedules = Schedule.filtered_schedules_table_data(from_time, to_time)

    # TODO: ExportFormnak általánosabb név... vagy mondjuk nem az exportfromot kellene filterformnak használni
    filter_form = ExportForm(
        start_date=from_time,
        end_date=to_time
    )

    return render_template('schedules/index.html',
                           sched_form=SchedulerForm(),
                           filter_form=filter_form,
                           schedules=schedules,
                           now=datetime.now())


@blueprint.route("/schedule/<id>/status/<string:state>")
def status(id, state):
    schedule = db_session.query(Schedule).get(int(id))
    scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler
    if state == 'RESUME':
        schedule.status = True
        db_session.commit()
        if schedule.job_id:
            scheduler.resume_job(schedule.job_id)
            return 'Sikeres modositas (RESUMED)'
        else:
            return 'Ehezz a schedule-hoz nincs felvett job_id.'
    elif state == 'PAUSE':
        schedule.status = False
        db_session.commit()
        if schedule.job_id:
            scheduler.pause_job(schedule.job_id)
            return 'Sikeres modositas (PAUSED)'
        else:
            return 'Ehezz a schedule-hoz nincs felvett job_id.'
    elif state == 'QUERY':
        return 'JOB jelenlegi állapota: {}'.format(schedule.status)


@blueprint.route("/schedule/<int:id>", methods=['GET'])
def show(id):
    print("now showing with ", id)
    schedule = db_session.query(Schedule).get(id)

    if not schedule:
        return redirect(url_for('schedule.index'))

    measure_config = LabelMap.get_label_value_map(schedule.equipment.slug, jsonpickle.decode(schedule.measure.config))
    measure = schedule.measure

    measure_service = app.kernel().service(measure.equipment.slug)

    # TODO: ezt ki kell purgálni, polymorfizmussal megvalósítani
    if measure.equipment.slug == 'field_strength_esmb_fft':
        conf = jsonpickle.decode(measure.config)
        if 'esmb_id' in conf:
            measure.esmb_measure = db_session.query(Measure).get(conf['esmb_id'])
    if measure.equipment.slug == 'frequency_ek_fft':
        conf = jsonpickle.decode(measure.config)
        if 'ek_id' in conf:
            measure.ek_measure = db_session.query(Measure).get(conf['ek_id'])

    if measure.equipment.slug == 'adam_relay':
        conf = jsonpickle.decode(measure.config)
        if 'adam_id' in conf:
            measure.ek_measure = db_session.query(Measure).get(conf['adam_id'])

    return render_template('schedules/view.html',
                           schedule=schedule,
                           measure=measure,
                           measure_config=measure_config,
                           handler_name=measure_service.client_handler_name,
                           now=datetime.now(),
                           shift_number=measure_service.SHIFT_NUMBER,
                           sched_form=SchedulerForm()
                           )


@blueprint.route("/schedule/<id>", methods=['DELETE'])
@app.all_schedule_permission.require()
def delete(id):
    try:
        schedule = db_session.query(Schedule).get(int(id))
        job_id = schedule.job_id
        schedule_id = schedule.id

        try:

            scheduler = app.kernel().service('scheduler')  # type: BackgroundScheduler

            if job_id is not None:
                scheduler.remove_job(job_id)

        except ApplicationException:
            kernel.app.logger.error('Scheduler is not in kernel, Maybe scheduler is disabled?')

        finally:
            db_session.delete(schedule)
            db_session.commit()
            kernel.app.logger.info(f'Deleted <Schedule[{schedule_id}]> from DB.')

    # FIXME: ez itt nagyon fura... usernek azt mondjuk minden ok, egyebkent meg JobLookUp error.
    except JobLookupError as e:
        kernel.app.logger.error(f"Job[{job_id}] lookup failed on delete of schedule[{schedule_id}]")

    return jsonify(
        dict(
            message=f"Mérési ütemezés {schedule_id} sikeresen törölve."
        )
    )


@blueprint.route("/schedule/<schedule_id>", methods=['POST'])
@app.all_schedule_permission.require()
def edit(schedule_id):
    schedule_entity = db_session.query(Schedule).get(schedule_id)  # type: Schedule

    sched_form = SchedulerForm(obj=schedule_entity)
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    scheduler = ScheduleManager()
    scheduler.set_schedule_data(sched_form.data)
    try:
        scheduler.reschedule(schedule_entity.job_id)
        return jsonify(dict(
            status=1,
            message='Measurement have been successfully re-scheduled.',
            schedule_id=schedule_id,
            measure_id=schedule_entity.measure_id
        ))
    except JobLookupError as e:
        app.kernel().app.logger.warning('Schedule[%s] not executed yet: %s' % (schedule_id, str(e)))
        return jsonify({'errors': {'global': 'Nem található ilyen feladat az ütemezőben.'}})


@blueprint.route("/schedule/<int:schedule_id>/detail/<int:run_id>", defaults={'page': 1}, methods=['GET'])
@blueprint.route("/schedule/<int:schedule_id>/detail/<int:run_id>/page/<int:page>", methods=['GET'])
def detail(schedule_id, run_id, page):
    print("now showing detail for ", schedule_id, " ", run_id)
    global PER_PAGE

    schedule = db_session.query(Schedule).get(schedule_id)
    measure_run = db_session.query(MeasureRun).get(run_id)
    measure = schedule.measure

    measure_service = app.kernel().service(measure.equipment.slug)

    measure_config = LabelMap.get_label_value_map(
        measure.equipment.slug,
        jsonpickle.decode(measure.config))

    sched_form = SchedulerForm(obj=schedule)

    total_count = db_session.query(func.count(MeasureResult.id)) \
        .filter(MeasureResult.measure_run_id == run_id).scalar()
    pagination = Pagination(total_count, page, PER_PAGE)
    if pagination.is_valid:
        offset = (page - 1) * PER_PAGE
        measure_query = db_session.query(MeasureResult) \
            .filter(MeasureResult.measure_run_id == run_id) \
            .order_by(desc(MeasureResult.created_at)) \
            .limit(PER_PAGE).offset(offset)

        measure_results = measure_query.all()
    else:
        measure_results = None
    print('available to get id')
    exporter = SingleMeasurementExporter(
        measure_run_id=measure_run.id,
        workstation_id=measure.equipment.workstation_id
    )
    exports = exporter.get_exports_list()

    return render_template(
        'measurements/results.html',
        schedule_id=schedule_id,
        result_name=measure_service.client_result_name,
        shift_number=measure_service.SHIFT_NUMBER,
        equipment_slug=measure_run.equipment_slug,
        from_str=str(measure_run.start_at),
        run_id=run_id,
        to_str=str(measure_run.ended_at),
        page=page,
        measure_run=measure_run,
        measure_config=measure_config,
        measure_results=measure_results,
        pagination=pagination,
        exports=exports,
        measure=measure_run.measure,
        origin=url_for('schedule.show', id=schedule_id),
    )


@blueprint.route("/measure-details/<int:id>/export", methods=['POST'])
def export(id):
    print("exporting in measuremnet base")
    measure_run = db_session.query(MeasureRun).get(id)
    isZip = bool(request.form.get("to_zip"))
    export = SingleMeasurementExporter(
        measure_run_id=id,
        workstation_id=measure_run.measure.equipment.workstation_id
    )
    export.run_export()
    if isZip:
        datetime_time.sleep(200)
        return export.download_response_zipped()
    else:
        return export.download_response()


@blueprint.route("/measure-details/<string:run_id>/export/download/<string:file_name>", methods=['GET'])
def download_export(run_id, file_name):
    print("downloeading export in meas base")
    file_path = os.path.join(app.kernel().app.config['EXPORT_FOLDER'], str(run_id), file_name)

    return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)
