import os
import jsonpickle
from http import HTTPStatus
from datetime import datetime
from datetime import timedelta
from datetime import time as datetime_time


from flask import (
    render_template,
    Blueprint,
    request,
    redirect,
    url_for,
    send_file,
    jsonify
)
from sqlalchemy import (
    func,
    asc,
    desc
)
from flask_babel import _
from apscheduler.jobstores.base import JobLookupError
from apscheduler.schedulers.background import BackgroundScheduler
from flask_classful import route


import fmeter
from fmeter.label_map import LabelMap
from fmeter.models import (
    Schedule,
    ScheduledJob,
    Measure,
    MeasureRun,
    MeasureResult,
    db_session
)
from fmeter.access_control import all_schedule_permission
from fmeter.pagination import Pagination
from fmeter.schedulemanager import ScheduleManager
from fmeter.forms.scheduler_form import SchedulerForm
from fmeter.forms.export_form import ExportForm
from fmeter.exporters import SingleMeasurementExporter
from fmeter.utils import __str2time
from fmeter.exceptions import ApplicationException
from . import Controller

PER_PAGE = 20

bp = Blueprint(
    'schedule',
    __name__,
    template_folder='../templates'
)

kernel = fmeter.get_kernel()


class ScheduleController(Controller):
    route_base = '/api/schedules'

    @property
    def scheduler(self) -> BackgroundScheduler:
        return self.kernel.service('scheduler')

    @property
    def schedule_manager(self) -> ScheduleManager:
        return self.kernel.service('schedule_manager')

    def index(self):
        schedules = Schedule.filtered_schedules_table_data()
        return jsonify(schedules)

    def get(self, id):

        schedule = db_session.query(Schedule).filter_by(id=id).one_or_none()

        return jsonify(schedule)

    # @all_schedule_permission.require()
    def delete(self, schedule_id):
        schedule = db_session.query(Schedule).get(schedule_id)

        if schedule is None:
            return jsonify({'message': f"Mérési ütemezés {schedule_id} nem található."})

        job_id = schedule.job_id

        # Delete the schedule first so the Schedule.job cascade removes the
        # scheduled_jobs row inside this ORM transaction, then tell APScheduler.
        # Removing the APScheduler job first double-deleted that row and raised
        # StaleDataError, aborting the deletion. See bp.delete() for details.
        try:
            db_session.delete(schedule)
            db_session.commit()
        except Exception as e:
            # Long-lived per-thread session: roll back so a failed delete cannot
            # poison it and break later scheduling on this worker thread.
            db_session.rollback()
            self.logger.exception(f"Failed to delete schedule[{schedule_id}]")
            return jsonify({'message': f"Mérési ütemezés {schedule_id} törlése sikertelen: {e}"})

        self.logger.info(f'Deleted <Schedule[{schedule_id}]> from DB.')

        if job_id is not None:
            try:
                self.scheduler.remove_job(job_id)
            except JobLookupError:
                self.logger.info(f"Job[{job_id}] already gone from scheduler on delete of schedule[{schedule_id}]")
            except ApplicationException:
                self.logger.error('Scheduler is not in kernel, Maybe scheduler is disabled?')

        return jsonify({
            'message': f"Mérési ütemezés {schedule_id} sikeresen törölve."
        })

    @route('/<int:schedule_id>/resume')
    @route('/<int:schedule_id>/pause')
    def pause_resume(self, schedule_id: int):
        """
        Action endpoint to toggle the pause/resume state of a specific schedule
        :param schedule_id:
        :return:
        """
        if request.url.endswith('pause'):
            self.schedule_manager.pause(schedule_id)
            return jsonify({
                'message': _('schedule paused'),
                'status':  False
            })
        elif request.url.endswith('resume'):
            self.schedule_manager.resume(schedule_id)
            return jsonify({
                'message': _('schedule resumed'),
                'status':  True
            })


@bp.route(
    rule="/api/queues/<int:queue_id>/schedules",
    defaults={'page': 1, 'per_page': 5, 'window_size': 15}
)
def api_schedule_index(queue_id, page, per_page, window_size):
    try:
        page = int(request.args.get('page') or page)
        per_page = int(request.args.get('per_page') or per_page)
        window_size = int(request.args.get('window_size') or window_size)

        from_time = datetime.now()
        to_time = from_time + timedelta(minutes=window_size)

        sq = db_session.query(Schedule) \
                       .outerjoin(Schedule.job) \
                       .outerjoin(Schedule.measure) \
                       .order_by(ScheduledJob.next_run_time.desc()) \
                       .filter(ScheduledJob.next_run_time is not None) \
                       .filter(Schedule.equipment.has(que_id=int(queue_id))) \
                       .filter(Schedule.run_type != 'immediate') \
                       .filter(ScheduledJob.next_run_time > from_time.timestamp(),
                               ScheduledJob.next_run_time < to_time.timestamp())

        pagination = Pagination(
            total_count=sq.count(),
            page=page,
            per_page=per_page
        )

        schedules = sq.paginate(pagination.page, pagination.per_page, False).items

        kernel.app.logger.info('api-request schedule-index of fetched %s/%s schedules' % (
            len(schedules),
            sq.count()
        ))

    except BaseException as e:
        return jsonify(
            message=str(e)
        )

    return jsonify(
        queue_id=queue_id,
        page=page,
        total_count=sq.count(),
        items=[m.to_json() for m in schedules],
        window_size=window_size
    )


# TODO: RM UNUSED
@bp.route('/schedules/', defaults={'from_str': None, 'to_str': None})
@bp.route('/schedules/fiter_by_date/<string:from_str>/<string:to_str>')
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


@bp.route("/schedule/<int:schedule_id>", methods=['GET'])
def show(schedule_id: int):
    print("now showing with ", schedule_id)
    schedule = db_session.query(Schedule).get(schedule_id)

    if not schedule:
        return redirect(url_for('schedule.index'))

    measure_config = LabelMap.get_label_value_map(schedule.equipment.slug, jsonpickle.decode(schedule.measure.config))
    measure = schedule.measure

    measure_service = fmeter.get_kernel().service(measure.equipment.slug)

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

    return render_template(
        'schedules/view.html',
        schedule=schedule,
        measure=measure,
        measure_config=measure_config,
        handler_name=measure_service.client_handler_name,
        now=datetime.now(),
        shift_number=measure_service.SHIFT_NUMBER,
        sched_form=SchedulerForm()
    )


@bp.route("/schedule/<int:schedule_id>", methods=['DELETE'])
# @all_schedule_permission.require()
def delete(schedule_id: int):
    schedule = db_session.query(Schedule).get(schedule_id)

    if schedule is None:
        return jsonify(message=f"Mérési ütemezés {schedule_id} nem található.")

    job_id = schedule.job_id

    # Delete the schedule first. The Schedule.job relationship cascades
    # (delete-orphan), so the backing scheduled_jobs row is removed inside this
    # same ORM transaction. Doing this BEFORE touching APScheduler avoids a
    # double delete of that row -- APScheduler manages scheduled_jobs through
    # its own DB connection, and deleting it there first made the ORM cascade
    # emit a second DELETE for an already-gone row (StaleDataError), which
    # aborted the whole deletion for active periodic/infinite schedules.
    try:
        db_session.delete(schedule)
        db_session.commit()
    except Exception as e:
        # The per-thread db_session is long-lived (see DbHandler); roll back so a
        # failed delete cannot poison it and break later scheduling on this thread.
        db_session.rollback()
        kernel.app.logger.exception(f"Failed to delete schedule[{schedule_id}]")
        return jsonify(message=f"Mérési ütemezés {schedule_id} törlése sikertelen: {e}")

    kernel.app.logger.info(f'Deleted <Schedule[{schedule_id}]> from DB.')

    # Drop the job from the running APScheduler instance. Its jobstore row was
    # just removed above, so a JobLookupError here is expected and benign.
    if job_id is not None:
        try:
            scheduler = fmeter.get_kernel().service('scheduler')  # type: BackgroundScheduler
            scheduler.remove_job(job_id)
        except JobLookupError:
            kernel.app.logger.info(f"Job[{job_id}] already gone from scheduler on delete of schedule[{schedule_id}]")
        except ApplicationException:
            kernel.app.logger.error('Scheduler is not in kernel, Maybe scheduler is disabled?')

    return jsonify(
        message=f"Mérési ütemezés {schedule_id} sikeresen törölve."
    )

# # TODO: POSSIBLE UNUSED ENDPOINT
# @bp.route("/schedule/<schedule_id>", methods=['POST'])
# @all_schedule_permission.require()
# def edit(schedule_id):
#     schedule_entity = db_session.query(Schedule).get(schedule_id)  # type: Schedule
#
#     sched_form = SchedulerForm(obj=schedule_entity)
#     if not sched_form.validate():
#         return jsonify({"errors": sched_form.errors})
#
#     scheduler = ScheduleManager()
#     scheduler.set_schedule_data(sched_form.data)
#     try:
#         scheduler.reschedule(schedule_entity.job_id)
#         return jsonify(dict(
#             status=1,
#             message='Measurement have been successfully re-scheduled.',
#             schedule_id=schedule_id,
#             measure_id=schedule_entity.measure_id
#         ))
#     except JobLookupError as e:
#         fmeter.get_kernel().app.logger.warning('Schedule[%s] not executed yet: %s' % (schedule_id, str(e)))
#         return jsonify({'errors': {'global': 'Nem található ilyen feladat az ütemezőben.'}})
#

# TODO: POSSIBLE UNUSED ENDPOINT
@bp.route("/schedule/<int:schedule_id>/detail/<int:run_id>", defaults={'page': 1}, methods=['GET'])
@bp.route("/schedule/<int:schedule_id>/detail/<int:run_id>/page/<int:page>", methods=['GET'])
def detail(schedule_id, run_id, page):
    print("now showing detail for ", schedule_id, " ", run_id)
    global PER_PAGE

    schedule = db_session.query(Schedule).get(schedule_id)
    measure_run = db_session.query(MeasureRun).get(run_id)
    measure = schedule.measure

    measure_service = fmeter.get_kernel().service(measure.equipment.slug)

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


# # TODO: POSSIBLE UNUSED ENDPOINT
# @bp.route("/measure-details/<int:id>/export", methods=['POST'])
# def export(id):
#     print("exporting in measuremnet base")
#     measure_run = db_session.query(MeasureRun).get(id)
#     isZip = bool(request.form.get("to_zip"))
#     export = SingleMeasurementExporter(
#         measure_run_id=id,
#         workstation_id=measure_run.measure.equipment.workstation_id
#     )
#     export.run_export()
#     if isZip:
#         datetime_time.sleep(200)
#         return export.download_response_zipped()
#     else:
#         return export.download_response()

#
# # TODO: POSSIBLE UNUSED ENDPOINT
# @bp.route("/measure-details/<string:run_id>/export/download/<string:file_name>", methods=['GET'])
# def download_export(run_id, file_name):
#     print("downloeading export in meas base")
#     file_path = os.path.join(fmeter.get_kernel().app.config['EXPORT_FOLDER'], str(run_id), file_name)
#
#     return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)


# @bp.route('/api/schedules/<int:schedule_id>/resume')
# @bp.route('/api/schedules/<int:schedule_id>/pause')
# def api_schedule_enabled(schedule_id: int):
#     """
#     Action endpoint to toggle the pause/resume state of a specific schedule
#     :param schedule_id:
#     :return:
#     """
#     if request.url.endswith('pause'):
#         kernel.service('schedule_manager').pause(schedule_id)
#         return jsonify(
#             message=_('schedule paused'),
#             status=False
#         )
#     elif request.url.endswith('resume'):
#         kernel.service('schedule_manager').resume(schedule_id)
#         return jsonify(
#             message=_('schedule resumed'),
#             status=True
#         )
