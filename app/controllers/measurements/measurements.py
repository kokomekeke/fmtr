import os
import jsonpickle
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from flask import render_template
from flask import Blueprint
from flask import request
from flask import flash
from flask import redirect
from flask import url_for
from flask import send_file
from flask import jsonify
from flask import abort

import app
from app.exporters.base_measurement import BaseMeasurementExport
from app.forms.scheduler_form import SchedulerForm
from app.label_map import LabelMap
from app.measurements.factory import MeasureFactory
from app.models import Measure, Equipment, MeasureRun, MeasureResult, Schedule, db_session
from app.pagination import Pagination
from app.scheduler import Scheduler
from app.utils import _datetime
import zipfile
from app.exceptions import MeasureException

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
save_fail_message = 'A mérés bementeinek mentése sikertelen!'
measurement_not_editable_message = "Nem szerkeszthető olyan mérés ami fut"


@blueprint.route("/measurements/<string:equipment_slug>", defaults={'page': 1}, methods=['GET'])
@blueprint.route("/measurements/<string:equipment_slug>/<int:page>", methods=['GET'])
def index(equipment_slug, page):
    equipment = Equipment.query.filter(Equipment.slug == equipment_slug).first()

    # TODO: modelhez
    total_count = db_session.query(func.count(Measure.id)).join(Equipment).filter(Equipment.id == equipment.id).scalar()
    pagination = Pagination(total_count, page, PER_PAGE)
    if not pagination.is_valid:
        page = 1

    offset = (page - 1) * PER_PAGE
    # TODO: modelhez
    measure_query = db_session.query(Measure).join(Equipment).filter(Equipment.id == equipment.id).order_by(
        desc(Measure.created_at)).limit(PER_PAGE).offset(offset)
    measures = measure_query.all()

    if equipment_slug == 'field_strength_esmb_fft' or equipment_slug == 'frequency_ek_fft':
        for x in measures:
            if equipment_slug == 'field_strength_esmb_fft':
                conf = jsonpickle.decode(x.config)
                if 'esmb_id' in conf:
                    x.esmb_measure = Measure.query.get(conf['esmb_id'])
            if equipment_slug == 'frequency_ek_fft':
                conf = jsonpickle.decode(x.config)
                if 'ek_id' in conf:
                    x.ek_measure = Measure.query.get(conf['ek_id'])

    return render_template(
        'measurements/index.html',
        equipment=equipment,
        measures=measures,
        sched_form=SchedulerForm(),
        pagination=pagination)


@blueprint.route("/measurement/<string:equipment_slug>/delete/<int:measure_id>", methods=['POST'])
def main_delete_measurement(equipment_slug, measure_id):
    measure = MeasureFactory.delete(measure_id=measure_id)
    flash('Mérés "%s" törölve')
    redirect(url_for('measurements.measurements.index', equipment_slug=equipment_slug))


@blueprint.route("/measurement/<string:equipment_slug>/create", methods=['GET', 'POST'])
def main_create_measurement(equipment_slug):
    """
    Create new measurement at POST, get new view for GET
    :param equipment_slug:
    :return:
    """
    application = app.kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure
    related_equipment_services = measure_service.get_related_services()
    related_form_factories = measure_service.get_related_form_factories()

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.create_get'):
        application.app.logger.info("Measurement '%s' module controller contains create_get." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.create_get'))
    else:

        # Get the factory for the form
        form_factory = application.service(equipment_slug + '_form_factory')
        # Create empty form
        form = form_factory.create_form()
        forms = dict()
        if measure_service.related_equipments is not None:
            for eq_name in measure_service.related_equipments:
                forms[eq_name] = related_form_factories[eq_name].create_form()

        # fft_from_data_with_esmb_id['esmb_id'] = esmb_measure.id

        sched_form = SchedulerForm()

        if request.method == 'POST':
            if form.validate():
                application.app.logger.info(
                    "Measurement '%s' create POST[%s] ..." % (equipment_slug, request.form['action']))

                # If the user not have permission to modify then show 403
                if not app.all_modify_permission.can():
                    application.app.logger.info(
                        "Current user no permission to modify '%s' measurement." % equipment_slug)
                    flash(save_permission_fail_message)
                    return jsonify({'status': 1, 'message': save_permission_fail_message})
                else:
                    try:
                        # Validate measurement
                        if not form.validate():
                            return jsonify({"errors": form.errors})

                        form_data_with_foreign_keys = form.data

                        application.app.logger.warning('Resolving equipment relations ...')
                        if measure_service.related_equipments is not None:
                            for eq_name in measure_service.related_equipments.keys():
                                application.app.logger.info('Measurement relation to "%s" trying to persist: %s' % (eq_name, forms[eq_name].data))
                                related_measure = MeasureFactory.create_and_save(
                                    form.data['name'],
                                    forms[eq_name].data,
                                    related_equipment_services[eq_name].equipment_db.id,
                                    int(forms[eq_name].data[related_equipment_services[eq_name].time_key]) + 5)
                                form_data_with_foreign_keys[measure_service.get_related_measure_foreign_key(eq_name)] = related_measure.id
                                application.app.logger.info('Related measurement "%s" saved.' % eq_name)
                        else:
                            application.app.logger.info('No equipment relations')

                        application.app.logger.warning('Form data with related equipment keys: %s' % form_data_with_foreign_keys)

                        # Save configuration to database
                        measure = MeasureFactory.create_and_save(
                            form.data['name'] if form.data['name'] is not None else str(datetime.now()),
                            form_data_with_foreign_keys,
                            measure_service.equipment_db.id,
                            form.data[measure_service.time_key] + 15  # TODO: recheck, ez mi?
                        )

                        application.app.logger.warning("Measurement '%s' saved successfully." % equipment_slug)
                        # return jsonify({'status': 1, 'message': save_success_message})

                    except Exception as e:
                        application.app.logger.error(str(e))
                        application.app.logger.warning("Measurement '%s' sheduling failed." % equipment_slug)
                        # flash(save_fail_message)
                        return jsonify({'errors': form.errors})

                    # if app.all_run_permission.can():
                    if request.form['action'] == 'start':
                        try:
                            application.app.logger.info("Try schedule '%s' measurement immediately ..." % equipment_slug)
                            measure_service.schedule_immediately(measure).schedule()
                        except MeasureException as e:
                            application.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)
                            return jsonify({"errors": {'global': e.args[0]}})
                    # else:
                    return jsonify({'status': 1, 'message': save_success_message})
                    # flash(save_success_message)
                    # return redirect(url_for('measurements.measurements.main_modify_measurement', equipment_slug = equipment_slug, measure_id = measure.id))
            else:
                return jsonify({"errors": form.errors})

                # return redirect(url_for(
                #     'measurements.measurements.main_modify_measurement',
                #     equipment_slug=equipment_slug,
                #     measure_id=measure.id))

        else:
            application.app.logger.info("Measurement '%s' create GET ..." % equipment_slug)

            if measure_service.is_working:
                form = form_factory.create_form(data=measure_service.config)
            else:
                form = form_factory.create_form(data={'name': str(datetime.now())})

            return render_template(
                "measurements/create.html",
                handler_name=measure_service.client_handler_name,
                equipment=measure_service.equipment_db,
                sched_form=sched_form,
                form=form,
                measure=measure_service,
                **forms)


@blueprint.route("/measurement/<string:equipment_slug>/edit/<int:measure_id>", methods=['GET', 'POST'])
def main_modify_measurement(equipment_slug, measure_id):
    """
    Edit existing measurement at POST, get new view for GET
    :param equipment_slug:
    :return:
    """
    application = app.kernel()  # type: Kernel

    # Get the measurement service intance from kernel
    measure_service = app.kernel().service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.edit'):
        application.app.logger.info("Measurement '%s' module controller contains edit." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.edit'))
    else:

        if measure_service.get_is_working():
            cur_measure_id = measure_service.measure.id
            if measure_id is cur_measure_id:
                flash(measurement_not_editable_message)
                return redirect('measurements.measurements.index', equipment_slug)
        # Get measurement from database
        measure_entity = Measure.query.get(measure_id)

        measure_obj = MeasureFactory.create_and_save(
            measure_entity.name,
            jsonpickle.decode(measure_entity.config),
            measure_entity.equipment_id,
            measure_entity.run_time)

        # Get the measurement service intance from kernel
        measure_service = app.kernel().service(equipment_slug)  # type: Measure
        # Get the factory for the form
        form_factory = application.service(equipment_slug + '_form_factory')
        # Create empty form
        form = form_factory.create_form(jsonpickle.decode(measure_entity.config))

        if request.method == 'POST' and form.validate():

            # If the user not have permission to modify then show 403
            if not app.all_modify_permission.can():
                application.app.logger.info("Current user no permission to modify '%s' measurement." % equipment_slug)
                flash(save_permission_fail_message)
                return jsonify({'status': 1, 'message': save_permission_fail_message})
            else:
                try:
                    # Validate measurement
                    if not form.validate():
                        return jsonify(
                            {
                                "errors": form.errors
                            }
                        )

                    # Save configuration to database
                    measure_entity = MeasureFactory.edit_and_save(
                        measure_entity.name,
                        jsonpickle.decode(measure_entity.config),
                        measure_entity.equipment_id,
                        measure_entity.run_time,
                        measure_entity.id
                    )
                    application.app.logger.warning("Measurement '%s' saved successfully." % equipment_slug)
                    return jsonify({'status': 1, 'message': save_success_message})
                except Exception as e:
                    application.app.logger.warning("Measurement '%s' sheduling failed." % equipment_slug)
                    flash(save_fail_message)
                    return jsonify({'': save_fail_message})

                if app.all_run_permission.can():
                    if request.form['action'] == 'start':
                        try:
                            application.app.logger.info(
                                "Try schedule '%s' measurement immediately ..." % equipment_slug)
                            measure_service.schedule_immediately(measure).schedule()

                            flash(scheduled_success_message)
                            return jsonify({'status': 1, 'message': scheduled_success_message})
                        except MeasureException as e:
                            application.app.logger.warning("Measurement '%s' scheduling failed." % equipment_slug)
                            flash(scheduled_fail_message)
                            return jsonify({"errors": {'global': e.args[0]}})

                else:
                    flash(scheduled_permission_fail_message)
                    return jsonify({"errors": {'global': scheduled_permission_fail_message}})


        else:
            if measure_service.is_working:
                form = form_factory.create_form(**measure_service.config)
            else:
                form = form_factory.create_form(data={'name': str(datetime.now())})

            sched_form = SchedulerForm()

            return render_template(
                "measurements/edit.html",
                sched_form=sched_form,
                form=form,
                measure=measure_entity)


@blueprint.route("/measurement/<string:equipment_slug>/schedule", methods=['POST'])
def main_schedule_measurement(equipment_slug):
    application = app.kernel()  # type: Kernel
    # Get the measurement service intance from kernel
    measure_service = application.service(equipment_slug)  # type: Measure

    if measure_service.frontend_enabled and app.utils.try_url_for('measurements.' + equipment_slug + '.schedule'):
        application.app.logger.info("Measurement '%s' module controller contains schedule." % equipment_slug)
        return redirect(url_for('measurements.' + equipment_slug + '.schedule'))
    else:

        # Get the factory for the form
        form_factory = application.service(equipment_slug + '_form_factory')
        # Create empty form
        form = form_factory.create_form()

        sched_form = SchedulerForm()
        if not sched_form.validate():
            return jsonify({
                "errors": sched_form.errors
            })

        meausure_form = form_factory.create_form()
        measure = MeasureFactory.create_and_save(
            meausure_form.data['name'],
            meausure_form.data,
            measure_service.equipment_db.id,
            meausure_form.data['interval'] + 15)

        scheduler = Scheduler()
        scheduler.set_measure(measure)
        # scheduler.get_schedule(measure)
        scheduler.set_measure_time(measure.run_time)
        scheduler.set_schedule_data(sched_form.data)

        if not scheduler.validate():
            return jsonify({"errors": scheduler.errors})

        scheduler.schedule()

        return jsonify({'status': 1, 'message': 'Mérés sikeresen mentve és ütemezve.'})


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


@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>",
    defaults={'from_str': None, 'to_str': None, 'page': 1}, methods=['GET'])
@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>",
    defaults={'page': 1}, methods=['GET'])
@blueprint.route(
    "/measurements/<string:equipment_slug>/results/<int:run_id>/<string:from_str>/<string:to_str>/page/<int:page>",
    methods=['GET'])
def results(equipment_slug, run_id, from_str, to_str, page):
    print("in results with ", equipment_slug)
    equipment = Equipment.query.filter(Equipment.slug == equipment_slug).first()
    measure_run = MeasureRun.query.get(run_id)
    print('available to get the id')
    exporter = BaseMeasurementExport(measure_run.id)
    exports = exporter.get_exports_list()
    json_conf = measure_run.measure.config

    from_time = __str2time(from_str)
    to_time = __str2time(to_str)
    if to_time is None or from_time is None:
        min_time = db_session.query(func.min(MeasureResult.created_at)) \
            .filter(MeasureResult.measure_run_id == measure_run.id).scalar()
        from_time = min_time
        to_time = min_time + timedelta(hours=24)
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

    if equipment_slug == 'field_strength_esmb_fft':
        conf = jsonpickle.decode(measure_run.measure.config)
        if 'esmb_id' in conf:
            measure_run.measure.esmb_measure = Measure.query.get(conf['esmb_id'])
    if equipment_slug == 'frequency_ek_fft':
        conf = jsonpickle.decode(measure_run.measure.config)
        if 'ek_id' in conf:
            measure_run.measure.ek_measure = Measure.query.get(conf['ek_id'])

    return render_template(
        'measurements/results.html',
        measure_run=measure_run,
        measure=measure_run.measure,
        measure_config=LabelMap.get_label_value_map(
            equipment.slug, jsonpickle.decode(measure_run.measure.config)),
        measure_results=measure_results,
        pagination=pagination,
        exports=exports,
        json_conf=json_conf,
        origin=url_for('measurements.measurements.index', equipment_slug=equipment_slug),
        from_time=from_time,
        to_time=to_time

    )


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export", methods=['POST'])
def export(equipment_slug, run_id, to_zip=False):  #
    measure_run = MeasureRun.query.get(run_id)
    measure_result_ids = request.form.getlist('export')
    measure_result_ids = [
        int(id) for id in measure_result_ids] if measure_result_ids else None
    print('measure_results_id' + str(measure_result_ids))
    to_zip = request.form.get("to_zip")
    to_zip = bool(to_zip)
    from_time = __str2time(request.form.get('from_time'), '%Y-%m-%d %H:%M:%S')
    to_time = __str2time(request.form.get('to_time'), '%Y-%m-%d %H:%M:%S')
    meas_export = BaseMeasurementExport(measure_run.id, from_time, to_time)
    meas_export.export_in_thread(measure_result_ids)
    if to_zip:
        return meas_export.download_response_zipped()
    else:
        return meas_export.download_response()


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download/<string:file_name>",
                 methods=['GET'])
def download_export(equipment_slug, run_id, file_name):
    print("normal")
    file_path = os.path.join(BaseMeasurementExport.EXPORT_FOLDER, str(run_id), file_name)
    return send_file(os.path.realpath(file_path), mimetype='text/plain', as_attachment=True)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/export/download_zipped/<string:file_name>",
                 methods=['GET'])
def download_export_zipped(equipment_slug, run_id, file_name):
    print("downloading zipped")
    file_path = os.path.join(BaseMeasurementExport.EXPORT_FOLDER, str(run_id), file_name)
    zip_file_name = file_path.replace(".csv", ".zip")
    print(zip_file_name)
    print(file_path)
    # zip_name = zipfile.ZipFile(zip_file_name, "w", zipfile.ZIP_DEFLATED)
    # zip_name.write(file_path, file_name)
    return send_file(os.path.realpath(zip_file_name), mimetype='text/plain', as_attachment=True)


@blueprint.route("/measurements/<int:measurement_id>/schedule", methods=['POST'])
@app.all_schedule_permission.require()
def schedule_measurement(measurement_id):
    print("schedule meas with", measurement_id)
    sched_form = SchedulerForm()
    if not sched_form.validate():
        return jsonify({"errors": sched_form.errors})

    measure = Measure.query.get(measurement_id)
    measure_config = jsonpickle.decode(measure.config)

    scheduler = Scheduler()
    scheduler.set_measure(measure)
    scheduler.set_measure_time(measure.run_time)
    scheduler.set_schedule_data(sched_form.data)

    if not scheduler.validate():
        return jsonify({"errors": scheduler.errors})

    scheduler.schedule()

    return jsonify({'status': 1, 'message': 'Measurement have been successfully scheduled.'})


# @blueprint.route("/measurements/<int:measurement_id>/schedule_now", methods=['POST'])
# def schedule_measurement_now(measurement_id):
#     print("schedule meas with" ,measurement_id)
#
#     measure = Measure.query.get(measurement_id)
#     measure_config = jsonpickle.decode(measure.config)
#
#     scheduler = Scheduler()
#     scheduler.set_measure(measure)
#     scheduler.set_measure_time(measure.run_time)
#     scheduler.set_immediate_run_type()
#     scheduler.set_schedule_data({'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S')+timedelta(seconds=5),'type': 'date'})
#     if not scheduler.validate():
#         return jsonify({"errors": scheduler.errors})
#
#     scheduler.schedule()
#
#     return jsonify({'status': 1, 'message': 'ikeresen elmentve'})


# TODO: ezt a részt újraírni+ kideírteni hogy a kliens oldalon hogyan fut le az egész,megkeresni a pontos kódot,bemásolni/post request írása kliens oldalon
@blueprint.route("/measurements/<int:measurement_id>/schedule_now", methods=['POST'])
@app.all_schedule_permission.require()
def schedule_measurement_now(measurement_id):
    print("scheduling now", measurement_id)
    measure = Measure.query.get(measurement_id)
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


@blueprint.route("/measurements/<measurement_id>/schedule", methods=['GET'])
@app.all_schedule_permission.require()
def measurement_schedules(measurement_id):
    print("queryiing schedules with ", measurement_id)
    schedules = Schedule.query.filter(Schedule.measure_id == measurement_id).all()
    return jsonify({'schedules': schedules})


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_conf", methods=['GET'])
def get_conf(equipment_slug, run_id):
    measure_run = MeasureRun.query.get(run_id)
    json_conf = measure_run.measure.config
    return jsonify(json_conf)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_keys", methods=['GET'])
def get_keys(equipment_slug, run_id):
    measure_run = MeasureRun.query.get(run_id)
    measure_keys = db_session.query(MeasureResult).filter(MeasureResult.measure_run_id == measure_run.id).all()
    return jsonify(measure_keys)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_size", methods=['GET'])
def get_size(equipment_slug, run_id):
    measure_run = MeasureRun.query.get(run_id)
    total_count = db_session.query(func.count(MeasureResult.id)).filter(
        MeasureResult.measure_run_id == measure_run.id).scalar()
    return jsonify(total_count)


@blueprint.route("/measurements/<string:equipment_slug>/results/<int:run_id>/get_result/<int:begin>/<int:end>",
                 methods=['GET'])
def get_result(equipment_slug, run_id, begin, end):
    measure_run = MeasureRun.query.get(run_id)
    limit = end - begin
    measure_query = db_session.query(MeasureResult) \
        .filter(MeasureResult.measure_run_id == measure_run.id) \
        .order_by(desc(MeasureResult.created_at)) \
        .limit(limit).offset(begin)

    measure_results = measure_query.all()
    measure_results
    return jsonify(measure_results)


def __str2time(string, time_format='%Y-%m-%d_%H:%M:%S'):
    if string is None:
        string = ''
    try:
        time = datetime.strptime(string, time_format)
    except ValueError:
        time = None

    return time
