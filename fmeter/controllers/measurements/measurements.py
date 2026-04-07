import json
import threading
import traceback

from datetime import datetime
from datetime import timedelta
from http import HTTPStatus

import jsonpickle
from flask import (
    Blueprint,
    jsonify,
    redirect,
    render_template,
    render_template_string,
    request,
    url_for,
    abort
)
from flask_classful import route
from flask_login import current_user
from flask_sqlalchemy import Pagination
from sqlalchemy import desc, asc
from sqlalchemy import func
from flask_babel import _

import fmeter
from fmeter.exceptions import (
    MeasureException,
    PersistenceException,
    DisableFunctionException
)
from fmeter.exporters import (
    SingleMeasurementExporter
)
from fmeter.controllers import Controller
from fmeter.forms.scheduler_form import SchedulerForm
from fmeter.label_map import LabelMap
from fmeter.measurements.factory import MeasureFactory
from fmeter.models import (
    User,
    Antenna,
    Equipment,
    EventLog,
    Measure,
    MeasureResult,
    MeasureRun,
    Schedule,
    Role,
    db_session,
)
from fmeter.measurements.base import MeasureService
from fmeter.pagination import Pagination as CustomPagination
from fmeter.schedulemanager import ScheduleManager

from fmeter.utils import (
    __str2time,
    _datetime
)
from fmeter.common import RuntimeMeasure

MINOR_MEASUREMENT_NAME = 'Segédmérés "%s" méréshez'
PER_PAGE = 10

bp = Blueprint(
    name='measurements.measurements',
    import_name=__name__,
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

socket = fmeter.get_kernel().socketio
kernel = fmeter.get_kernel()


@kernel.app.after_request
def after_all_requests(response):
    """
    Closing DB session at the end of request handling
    :param response:
    :return:
    """
    db_session.close_session(thread_id=threading.get_ident())
    return response


@bp.route("/api/additional_calculations/", methods=['GET'])
def api_additional_calculations():
    return jsonify(LabelMap.get_label_value_map('additional_calculations'))  # FIXME: Ez így nem jó, most ki van
                                                                             # kommentelve ahol "használjuk", de ez így nem fut


@bp.route("/<string:equipment_slug>/api/equipment/")
def api_equipment_detail(equipment_slug):
    """
    JSON endpoint to get equipment model.
    :param equipment_slug:
    :return:
    """
    with RuntimeMeasure() as rm:
        try:

            fmeter.get_kernel().app.logger.info('api-request equipment-detail for "%s" ...' % equipment_slug)
            equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
            fmeter.get_kernel().app.logger.info(
                'api-request equipment-detail of "%s" fetched "%s" equipment' % (equipment_slug))

        except BaseException as e:
            return jsonify(dict(
                message=str(e)
            ))
        finally:
            rm.log()
    return jsonify({
        'handlerName': kernel.service(equipment_slug).client_handler_name,
        **equipment.to_json()
    })


@bp.route('/api/queues/<int:queue_id>')
def api_queue_state(queue_id: int):
    equipments = db_session.query(Equipment).filter(*[
        Equipment.que_id == queue_id,
        Equipment.workstation_id == kernel.workstation.id
    ]).all()

    return jsonify({
        'equipments': equipments,
        **kernel.service(f"queue_handler_{queue_id}").state
    })


@bp.route('/api/workstation')
def api_workstation():

    return jsonify({
        'systemClock':   kernel.service('system_clock').timestamp,
        'services':      kernel.service('host_diagnostics').services,
        'isStorage':     kernel.app.config['DISABLE_UI_EDIT'],
        'loggedInUsers': User.get_logged_in_users(),
        **kernel.workstation.to_json(additional_attributes=['queue_ids'])
    })


@bp.route('/api/user')
def api_user():
    return jsonify({
        'username':    current_user.username,
        'isAdmin': current_user.has_role(role='administrator')
    })


@bp.route('/api/equipments')
def api_equipments():
    if not current_user.is_authenticated:
        abort(HTTPStatus.UNAUTHORIZED)

    if kernel.app.config['SHOW_ALL_MEASUREMENT']:
        return jsonify(
            db_session.query(Equipment).order_by(asc(Equipment.workstation_id)).order_by(asc(Equipment.name)).all()
        )
    else:

        if fmeter.all_view_permission.can():
            equipments = db_session.query(Equipment).filter_by(
                workstation_id=kernel.workstation.id,
                visible=True
            ).order_by(asc(Equipment.name)).all()
        else:
            equipments = db_session.query(Equipment).filter_by(
                workstation_id=fmeter.get_kernel().workstation.id,
                visible=True
            ).join(Equipment.roles).join(Role.users).filter_by(
                id=current_user.id
            ).order_by(asc(Equipment.name)).all()

        return jsonify(equipments)


@bp.route(
    '/api/<string:equipment_slug>/measures/',
    defaults={
        'page': 1,
        'per_page': 10,
        'search_text': ''
    }
)
def api_measure_index(equipment_slug, page, per_page, search_text):

    route_base = '/api/runs/'

    def index(self):

        p = self._get_measure_runs_paginated(
            begin=request.args.get('begin'),
            end=request.args.get('end'),
            measure_id=request.args.get('measureId')
        )

        self.logger.info('api-request run-index of "%s"' % p.total)
        return jsonify({
            'total_count': p.total,
            'per_page': p.per_page,
            'page': p.page,
            'items': [
                r.to_json(
                    additional_attributes=['parameters'],
                    blacklisted_attributes=['serialized_parameters']
                ) for r in p.items
            ]
        })

    @staticmethod
    def _get_measure_runs_paginated(begin=None, end=None, measure_id: int = None) -> Pagination:

        filters = []

        if measure_id is not None:
            filters.append(MeasureRun.measure_id == measure_id)
        if begin is not None:
            filters.append(MeasureRun.start_at >= begin)
        if end is not None:
            filters.append(MeasureRun.start_at <= end)

        return db_session.query(MeasureRun).filter(*filters).order_by(desc(MeasureRun.start_at)).paginate()


class MeasureView(Controller):

    route_base = '/api/measures/'

    def index(self):

        p = self._get_measures_paginated(
            equipment_slug=request.args.get('equipment_slug'),
            search_text=request.args.get('search_text', '')
        )

        return jsonify({
            'total_count': p.total,
            'page':        p.page,
            'per_page':    p.per_page,
            'items':       [
                m.to_json(
                    additional_attributes=[],
                    blacklisted_attributes=['config']
                ) for m in p.items
            ]
        })

    def get(self, id):
        self.logger.info(f'<Measure[{id}]> fetched')
        return jsonify(db_session.query(Measure).get(id).to_json(additional_attributes=[
            'equipment'
        ]))

    @route('/<measure_id>/configuration')
    def configuration(self, measure_id):

        measure = db_session.query(Measure).filter(Measure.id == measure_id).one_or_none()
        if measure is None:
            abort(HTTPStatus.BAD_REQUEST)

        return jsonify(measure.mapped_configuration)

    @staticmethod
    def _get_equipment(slug) -> Equipment:
        return db_session.query(Equipment).filter_by(slug=slug).one_or_none()

    def _get_measures_paginated(self, equipment_slug: str = None, search_text: str = '') -> Pagination:

        if equipment_slug:
            equipment = self._get_equipment(equipment_slug)
            return db_session.query(Measure).filter_by(major=True).join(Equipment).filter(
                Equipment.id == equipment.id,
                Measure.name.ilike(f'%{search_text}%')
            ).order_by(asc(Measure.name)).paginate()
        else:
            return db_session.query(Measure).filter_by(major=True).filter(
                Measure.name.ilike(f'%{search_text}%')
            ).order_by(asc(Measure.name)).paginate()


@bp.route("/view/measure/configuration/<int:measure_id>/")
def view_measure_configuration(measure_id):
    """
    TODO: kivenni, csak amiatt van benne, mert csak templatekent taroljuk a mertekegysegeket
    :param measure_id:
    :return:
    """
    with RuntimeMeasure() as rm:
        try:
            kernel.app.logger.info('api-request measure-detail for "%s" ...' % measure_id)
            measure = db_session.query(Measure).filter(Measure.id == measure_id).one()
            kernel.app.logger.info('api-request measure-detail of "%s" fetched "%s" measure' % (measure_id))

        except BaseException as e:
            return jsonify(message=str(e))
        finally:
            rm.log()
    return render_template_string(
        """
        <table id="configurationTable" class="" style="width: 100%;">
            <tbody>
                {% include 'measurements/' + equipment.slug + '/config_form_static.html' ignore missing %}
            </tbody>
        </table>
        """,
        equipment=measure.equipment,
        measure_config=measure.mapped_configuration,
        shift_number=99
    )


@bp.route(
    '/api/measures/<int:measure_id>/runs/',
    defaults={'page': 1, 'per_page': 10, 'begin': None, 'end': None}
)
def api_run_index(measure_id, page, per_page, begin, end):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)
    begin = request.args.get('begin') or begin
    end = request.args.get('end') or end

    with RuntimeMeasure() as rm:
        try:
            # from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
            # to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')

            kernel.app.logger.info('api-request run-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
                measure_id,
                begin,
                end,
                per_page,
                page
            ))

            filters = [MeasureRun.measure_id == measure_id]
            if begin is not None:
                filters.append(MeasureRun.start_at >= begin)
            if end is not None:
                filters.append(MeasureRun.start_at <= end)

            run_query = db_session.query(MeasureRun).filter(*filters).order_by(desc(MeasureRun.start_at))
            runs = run_query.paginate(page, per_page, False).items

            kernel.app.logger.info(
                'api-request run-index of "%s" fetched %s/%s runs' % (measure_id, len(runs), run_query.count()))

        except BaseException as e:
            traceback.print_exc()
            return jsonify(message=str(e))
        finally:
            rm.log()

    return jsonify({
        'total_count': run_query.count(),
        'per_page': per_page,
        'page': page,
        'items': [
            r.to_json(
                additional_attributes=['parameters'],
                blacklisted_attributes=['serialized_parameters']
            ) for r in runs
        ]
    })


@bp.route("/api/data/segments/run/<int:run_id>/", methods=['GET'],
          defaults=dict(page=1, per_page=10, from_str=None, to_str=None))
def api_segments(run_id, page, per_page, from_str, to_str):
    page = int(request.args.get('page') or page)
    per_page = int(request.args.get('per_page') or per_page)

    run = db_session.query(MeasureRun).get(run_id)  # type: MeasureRun
    q = run.results_query.order_by(desc(MeasureResult.created_at))

    # pagination = Pagination(total_count=q.count(), page=page, per_page=per_page)
    paginated = q.paginate(page, per_page, False).items

    segments = [dict(timestamp=datetime.strftime(r.created_at, UI_TIME_FORMAT), result_id=r.id) for r in paginated]

    return jsonify({
        'items':       segments,
        'per_page':    per_page,
        'page':        page,
        'total_count': q.count()
    })


@bp.route("/api/results/", methods=['POST'])
@bp.route("/api/data/results/<int:result_id>/", methods=['GET'],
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


@bp.route("/api/measure/schedules/<int:measure_id>/", defaults=dict(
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

    with RuntimeMeasure() as rm:
        try:
            from_time = __str2time(from_str, time_format='%Y-%m-%d %H:%M:%S')
            to_time = __str2time(to_str, time_format='%Y-%m-%d %H:%M:%S')

            kernel.app.logger.info('[API] schedule-index for "%s": begin=%s, end=%s, per-page=%s, page=%s ...' % (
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

            schedules = schedule_query.paginate(page, per_page, False).items

            kernel.app.logger.info('api-request schedule-index of "%s" fetched %s/%s schedules' % (
                measure_id,
                len(schedules),
                schedule_query.count()
            ))

        except BaseException as e:
            return jsonify(message=str(e))
        finally:
            rm.log()
    return jsonify([m.to_json() for m in schedules])


@bp.route("/measurements/<string:equipment_slug>/", methods=['GET'])
def index(equipment_slug):
    """
    View function of the Equipment index page
    :param equipment_slug: Slug of the Equipment model
    :return:
    """
    print('hadddd: ', equipment_slug)
    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).one_or_none()
    if not equipment:
        abort(404)

    if fmeter.all_view_permission.can() or fmeter.EquipmentViewPermission(equipment.id).can():

        measure_service = kernel.service(equipment_slug)  # type: MeasureService

        return render_template(
            'measurements/index.html',
            equipment=equipment,
            handler_name=measure_service.client_handler_name,
        )

    else:  # Access denied
        abort(403)


@bp.route("/measurement/<string:equipment_slug>/event_log", methods=['GET'])
def event_log(equipment_slug):
    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).one_or_none()
    return db_session.query(EventLog).filter(EventLog.equipment_id == equipment.id).order_by(
        desc(EventLog.timestamp)).all()


@bp.route('/api/measures', methods=['DELETE'])
def api_delete_measure():
    measure_ids = request.json.get('measureIds')

    for measure_id in measure_ids:
        measure_to_mark = db_session.query(Measure).filter_by(id=measure_id).one_or_none()
        measure_to_mark.can_be_deleted = True

    # if not measure_to_mark:
    #     return jsonify(message=_('Measure does not exist'))

    db_session.commit()

    return jsonify(message=_("%(measure_name)s marked for deletion", measure_name=len(measure_ids)))


@bp.route("/measurement/<string:equipment_slug>/create", methods=['GET'])
def main_create_measurement(equipment_slug):
    print("1233", equipment_slug)
    kernel.app.logger.info(f"Processing request to creat new {equipment_slug} measurement definition")

    measure_service = kernel.service(equipment_slug)  # type: MeasureService

    # Generating forms
    form_factory = kernel.service(equipment_slug + '_form_factory')
    form = form_factory.create_form(data={'name': '%s' % datetime.now().strftime('%Y%m%d%H%M')})
    forms = generate_forms(measure_service)

    equipment = db_session.query(Equipment).filter_by(slug=equipment_slug).one_or_none()
    return render_template(
        "measurements/edit.html",
        que_id=str(equipment.que_id),
        handler_name=measure_service.client_handler_name,
        equipment=measure_service.equipment_db,
        sched_form=SchedulerForm(),
        form=form,
        service=measure_service,
        measure=Measure(),
        today=datetime.today(),
        tomorrow=datetime.today() + timedelta(days=1),
        **forms
    )


@bp.route("/measurement/<string:equipment_slug>/edit/<int:measure_id>", methods=['GET'])
def main_modify_measurement(equipment_slug, measure_id):
    kernel.app.logger.info(f"Measurement '{equipment_slug}' edit GET ...")
    measure_service = kernel.service(equipment_slug)  # type: Measure
    form_factory = kernel.service(equipment_slug + '_form_factory')
    sched_form = SchedulerForm()

    measurement_model = db_session.query(Measure).get(measure_id)
    model = jsonpickle.decode(measurement_model.config)
    model['name'] = measurement_model.name
    form = form_factory.create_form(data=model)
    forms = generate_forms(measure_service, initial=initialize_persisted_data(measure_service, measure_id))

    apply_relations_to_form(measure_service, form, model)

    kernel.app.logger.info(f"Measurement {measurement_model.id} form data: {form.data}")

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
        **forms
    )


@bp.route("/job/kill/<int:que_id>/<int:schedule_id>", methods=['POST', 'GET'])
def kill_measurement_job(que_id, schedule_id):
    """
    This endpoint is used by the "Leállítás" button on the QueueWidget.
    :param que_id:
    :param schedule_id:
    :return: JSON response alert box.
    """
    try:
        if fmeter.all_modify_permission.can():
            queue_handler = fmeter.get_kernel().service('queue_handler_' + str(que_id))  # type: QueueHandler
            queue_handler.remove_job(schedule_id=schedule_id)

            return jsonify({
                'msg_class': "alert-success",
                'message': f"Mérési feladat {schedule_id} kilőve"
            })
        else:
            return jsonify({
                'msg_class': "warning",
                'message': 'Nincs jogod a művelet végrehajtására.'
            })
    except BaseException as e:
        return jsonify({
            'msg_class': "alert-danger",
            'message': str(e)
        })


@bp.route("/measurement/apply", methods=['POST'])
def main_apply_measurement_changes():
    """
    Create new measurement at POST, get new view for GET
    :param equipment_slug:
    :return:
    """

    equipment_slug = request.form['equipment_slug']
    equipment = db_session.query(Equipment).filter_by(slug=equipment_slug).one_or_none()

    # Get the measurement service instance from kernel
    measure_service = kernel.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and fmeter.utils.try_url_for(f"measurements.{equipment_slug}.create_get"):

        kernel.app.logger.info(f"Measurement '{equipment_slug}' module controller contains create_get.")
        return redirect(url_for(f"measurements.{equipment_slug}.edit"))

    else:

        # Get the factory for the form
        form_factory = kernel.service(f"{equipment_slug}_form_factory")
        # Create empty form
        form = form_factory.create_form()
        # Create empty form for all related equipment
        forms = generate_forms(measure_service)
        # Create scheduler form

        kernel.app.logger.info(f"Measurement '{equipment_slug}' action[{request.form['action']}] ...")

        if validate_forms(forms) and form.validate():

            # If the user not have permission to modify then show 403
            if not fmeter.all_modify_permission.can() and not fmeter.EquipmentModifyNeed(str(equipment.id)):

                kernel.app.logger.info(f"Current user no permission to modify '{equipment_slug}' measurement.")
                return jsonify({
                    'status': 1,
                    'message': save_permission_fail_message
                })

            if request.form['action'] == 'create':
                try:
                    form_data_with_foreign_keys = create_related_forms(measure_service, form, forms)
                    kernel.app.logger.warning('Form[%s] data with related equipment keys: %s' % (
                        measure_service.name,
                        json.dumps(form_data_with_foreign_keys, indent=4, sort_keys=True)
                    ))

                    # Save configuration to database
                    measure = MeasureFactory.create_and_save(
                        form.data['name'],
                        form_data_with_foreign_keys,
                        measure_service.equipment_db.id,
                        form.data[measure_service.time_key] + 9  # TODO: recheck, ez mi?
                    )

                    kernel.app.logger.warning(f"Measurement '{equipment_slug}' saved successfully.")
                    return jsonify({
                        'link': url_for(
                                    endpoint='measurements.measurements.main_modify_measurement',
                                    equipment_slug=equipment_slug,
                                    measure_id=measure.id
                                )
                    })

                except Exception as e:
                    kernel.app.logger.error(str(e))
                    kernel.app.logger.warning(f"Measurement '{equipment_slug}' creation failed.")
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
                    kernel.app.logger.warning('Form[%s] data with related equipment keys: %s' % (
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
                    kernel.app.logger.error(str(e))
                    kernel.app.logger.info(traceback.print_exc())
                    kernel.app.logger.warning(f"Measurement '{equipment_slug}' save failed.")
                    return jsonify(merge_errors(
                        main_form=form,
                        forms=forms,
                        msg=str(e)
                    ))

                kernel.app.logger.warning(f"Measurement '{equipment_slug}' saved successfully.")
            if request.form['action'] == 'start':
                try:
                    kernel.app.logger.info(f"Try schedule '{equipment_slug}' measurement immediately ...")
                    measure_service.schedule_immediately(measure)
                    # else:
                    return jsonify({
                        'status': 1,
                        'message': _('Measure saved successfully, and scheduled.')
                    })
                except MeasureException as e:
                    kernel.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)
                    return jsonify({
                        "errors": {'global': e.args[0]}
                    })
                except DisableFunctionException as de:
                    kernel.app.logger.warning(str(de))
                    return jsonify({
                        "errors": {'global': de.args[0]}
                    })

            if request.form['action'] == 'delete':
                try:
                    deleted_measurement = MeasureFactory.delete(request.form['measure_id'])

                    kernel.app.logger.warning(f"Measurement '{equipment_slug}' deleted successfully.")

                    return jsonify({
                        'link': url_for(
                            endpoint='measurements.measurements.index',
                            equipment_slug=equipment_slug
                        )
                    })
                except Exception as e:
                    kernel.app.logger.error(str(e))
                    kernel.app.logger.warning(f"Measurement '{equipment_slug}' sheduling failed.")

                    return jsonify({
                        'errors': {'global': delete_fail_message}
                    })

            return jsonify({
                'status': 1,
                'message': _('Measure saved successfully.')
            })
        else:
            e = merge_errors(
                main_form=form,
                forms=forms
            )
            kernel.app.logger.warning(f"Measurement '{equipment_slug}' is not valid: {e}")
            return jsonify(e)


@bp.route("/measurement/<string:equipment_slug>/schedule", methods=['POST'])
def main_schedule_measurement(equipment_slug):
    application = fmeter.get_kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and fmeter.utils.try_url_for('measurements.' + equipment_slug + '.schedule'):
        application.app.logger.info("Measurement '%s' module controller contains schedule." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.schedule'))
    else:
        try:
            if fmeter.get_kernel().app.config['DISABLE_SCHEDULER'] == True or fmeter.get_kernel().app.config[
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

            scheduler = ScheduleManager()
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
            kernel.app.logger.error(str(e))
            kernel.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)

            return jsonify({'errors': {'global': str(e)}})
        except DisableFunctionException as de:
            kernel.app.logger.warning(str(de))
            return jsonify({"errors": {'global': de.args[0]}})


@bp.route("/measurement/<string:equipment_slug>/validate", methods=['POST'])
def main_validate_measurement(equipment_slug):
    application = fmeter.get_kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and fmeter.utils.try_url_for('measurements.' + equipment_slug + '.validate'):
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


@bp.route("/markers/<int:result_id>", methods=['GET', 'POST'])
def markers(result_id):
    """
    List markers of the MeasureResult on GET, save markers on POST.
    :param result_id: Id of the containing MeasureResult
    :return: JSON list of markers points.
    """
    measure_result = db_session.query(MeasureResult).get(result_id)

    if request.method == 'POST':
        if fmeter.get_kernel().app.config['DISABLE_UI_EDIT']:
            fmeter.get_kernel().app.logger.warning('User interface is disabled')
            return jsonify({"errors": {'global': 'A felhasználói felület csak olvasható módban fut.'}}), 403
        else:
            measure_result.markers = request.json
            fmeter.get_kernel().app.logger.warning(
                'Save markers to measure-result[%s]: %s' % (measure_result.id, measure_result.markers))
            db_session.add(measure_result)
            db_session.commit()
            return jsonify(measure_result.effective_markers)
    else:
        return jsonify(measure_result.effective_markers)


@bp.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>",
    defaults=dict(
        page=1,
        window=None
    ),
    methods=['GET'])
@bp.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>/page/<int:page>",
    defaults=dict(
        window=None
    ),
    methods=['GET'])
@bp.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>",
    defaults=dict(
        from_str=None,
        to_str=None,
        page=1,
        window=None
    ),
    methods=['GET'])
def results(equipment_slug, run_id, from_str, to_str, page, window):
    equipment = db_session.query(Equipment).filter(Equipment.slug == equipment_slug).first()
    measure_run = db_session.query(MeasureRun).get(run_id)

    # Get the measurement service instance from kernel
    measure_service = fmeter.get_kernel().service(equipment_slug)  # type: MeasureService

    exporter = SingleMeasurementExporter(
        measure_run=measure_run,
        equipment=equipment,
        workstation=fmeter.get_kernel().workstation)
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

    pagination = CustomPagination(total_count, page, PER_PAGE)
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


@bp.route("/measurements/<string:equipment_slug>/result/delete/<int:run_id>", methods=['DELETE'])
def delete_run(equipment_slug, run_id):
    try:
        kernel.app.logger.warning("Measure-run %s-%s delete ..." % (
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
        kernel.app.logger.warning("Measure-run id=%s, start=%s deleted (took %s seconds)." % (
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


@bp.route("/measurements/<int:measurement_id>/schedule", methods=['POST'])
@fmeter.all_schedule_permission.require()
def schedule_measurement(measurement_id):
    print("schedule meas with", measurement_id)
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    measure = db_session.query(Measure).get(measurement_id)
    measure_config = jsonpickle.decode(measure.config)

    scheduler = ScheduleManager()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})


@bp.route("/measurements/<int:measurement_id>/schedule_now", methods=['POST'])
def schedule_measurement_now(measurement_id):
    """
    Schedule a measurement immediately
    :param measurement_id: id of the measurement to be scheduled
    :return:
    """
    measure = db_session.query(Measure).get(measurement_id)

    # Check for equipment permission
    if fmeter.all_schedule_permission.can() or fmeter.EquipmentSchedulePermission(measure.equipment_id).can():

        scheduler = ScheduleManager()
        scheduler.set_measure(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_immediate_run_type()

        padding = timedelta(seconds=5)
        run_date = datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S') + padding

        scheduler.set_schedule_data(dict(
            run_date=run_date,
            type='date'
        ))

        try:
            scheduler.schedule()
        except MeasureException as e:
            return jsonify({"errors": {'global': e.args[0]}})

        return jsonify(dict(
            status=1,
            message='Sikeresen elmentve.'
        ))

    else:  # Access denied
        abort(403)


@bp.route("/measurements/<measure_id>/schedule", methods=['GET'])
@fmeter.all_schedule_permission.require()
def measurement_schedules(measure_id):
    schedules = db_session.query(Schedule).filter(Schedule.measure_id == measure_id).all()
    return jsonify({'schedules': schedules})


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_conf", methods=['GET'])
def get_conf(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    json_conf = measure_run.measure.config
    return jsonify(json_conf)


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_keys", methods=['GET'])
def get_keys(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    measure_keys = db_session.query(MeasureResult).filter(MeasureResult.measure_run_id == measure_run.id).all()
    return jsonify(measure_keys)


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_size", methods=['GET'])
def get_size(equipment_slug, run_id):
    measure_run = db_session.query(MeasureRun).get(run_id)
    total_count = db_session.query(func.count(MeasureResult.id)).filter(
        MeasureResult.measure_run_id == measure_run.id).scalar()
    return jsonify(total_count)


@bp.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_result/<int:begin>/<int:end>",
          methods=['GET'])
def get_result(equipment_slug, run_id, begin, end):
    measure_run = db_session.query(MeasureRun).get(run_id)
    limit = end - begin
    measure_query = db_session.query(MeasureResult) \
        .filter(MeasureResult.measure_run_id == measure_run.id) \
        .order_by(desc(MeasureResult.created_at)) \
        .limit(limit).offset(begin)

    measure_results = measure_query.all()
<<<<<<< Updated upstream
=======
    print(jsonify(measure_results))
>>>>>>> Stashed changes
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
    kernel.app.logger.info(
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
    kernel.app.logger.info(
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
            kernel.app.logger.info(
                'Measurement relation to "%s" trying to persist: %s' % (eq_name, forms[eq_name].data))

            related_measure = MeasureFactory.create_and_save(
                MINOR_MEASUREMENT_NAME % form.data['name'],
                forms[eq_name].data,
                related_equipment_services[eq_name].equipment_db.id,
                int(forms[eq_name].data[related_equipment_services[eq_name].time_key]) + 5,
                major=False)
            form_data_with_foreign_keys[
                measure_service.get_related_measure_foreign_key(eq_name)] = related_measure.id

            kernel.app.logger.info('Related measurement "%s" saved.' % eq_name)
    else:
        kernel.app.logger.info('No equipment relations')
    return form_data_with_foreign_keys


def persist_related_forms(measure_service, form, forms=dict()):
    form_data_with_foreign_keys = form.data

    kernel.app.logger.info('Measurement "%s" form data: %s' % (measure_service.name, form.data))
    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:

        for eq_name in measure_service.related_equipments.keys():
            kernel.app.logger.info(
                'Measurement relation to "%s" trying to persist: %s' % (eq_name, forms[eq_name].data))
            related_measure = MeasureFactory.edit_and_save(
                MINOR_MEASUREMENT_NAME % form.data['name'],
                forms[eq_name].data,
                related_equipment_services[eq_name].equipment_db.id,
                int(forms[eq_name].data[related_equipment_services[eq_name].time_key]) + 5,
                id=form.data[measure_service.related_equipments[eq_name]],
                major=False)
            form_data_with_foreign_keys[measure_service.get_related_measure_foreign_key(eq_name)] = related_measure.id

            kernel.app.logger.info('Related measurement "%s" saved.' % eq_name)
    else:
        kernel.app.logger.info('No equipment relations')
    return form_data_with_foreign_keys


def schedule_related_forms(measure_service, measure_entity: Measure, form, forms=dict()):
    # form_data_with_foreign_keys = form.data
    kernel.app.logger.info('Measurement "%s" scheduler form data: %s' % (
        measure_service.name,
        form.data if hasattr(form, 'data') else form
    ))
    related_equipment_services = measure_service.get_related_services()
    if measure_service.related_equipments is not None:
        related_measurement_map = measure_entity.related_measurements_map

        for eq_name in measure_service.related_equipments.keys():
            kernel.app.logger.info(
                'Measurement relation to "%s" trying to schedule: %s' % (eq_name, forms[eq_name].data))

            related_measurement_enitity = related_measurement_map[eq_name]

            scheduler = ScheduleManager()
            scheduler.set_measure(related_measurement_enitity)
            scheduler.set_measure_time(
                related_measurement_enitity.run_time)  # TODO mérés időtartamának számítása / becslése
            scheduler.set_schedule_data(forms[eq_name].data)

            scheduler.schedule()

            kernel.app.logger.info('Related measurement "%s" scheduled.' % eq_name)
    else:
        kernel.app.logger.info('No equipment relations')


def initialize_persisted_data(measure_service, measure_id):
    measurement_model = db_session.query(Measure).get(measure_id)
    config = jsonpickle.decode(measurement_model.config)

    kernel.app.logger.info('Load measurement[%s] config: %s' % (measurement_model.id, measurement_model.config))
    kernel.app.logger.info(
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
@bp.route('/get_k_factor', methods=['POST'])
def get_narda_k_factor():
    antenna_id = request.form['antenna']
    k_fact = db_session.query(Antenna).get(antenna_id).k_factor
    return json.dumps({'k_factor': k_fact})
