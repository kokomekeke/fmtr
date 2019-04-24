import calendar
import importlib
import json
import math
import re
import time
import traceback
from collections import OrderedDict
from datetime import datetime
from math import ceil

import eventlet
import jsonpickle

import app
from app.common import LoggableMixin
from app.exceptions import MeasureException, DisableFunctionException, CommunicationError, OpenError
from app.label_map import LabelMap
from app.models import Equipment as EquipmentModel, Antenna
from app.models import GlobalVar
from app.models import Measure as MeasureModel
from app.models import MeasureResult
from app.models import MeasureRun
from app.models import Schedule
from app.models import Workstation
from app.models import EventLog
from app.models import db_session
from app.scheduler import Scheduler
from equipments.equipment_base import Equipment

kernel = app.kernel()


class PhysicalValueBuilder(object):

    def __init__(self, owner_builder, key, value=None, unit=None, label=None, precision=3):
        self.owner_builder = owner_builder
        self.key = key
        self.label = label if label is not None else key
        self.value = value
        self.unit = unit
        self.precision = precision

    def __repr__(self):
        return str({
            'key': self.key,
            'label': self.label,
            'value': self.value,
            'unit': self.unit
        })

    def __str__(self):
        return str(self.build())

    def set_key(self, key):
        self.key = key
        return self

    def set_value(self, value):
        self.value = value
        return self

    def set_unit(self, unit):
        self.unit = unit
        return self

    def set_value_from_owner(self, muliply=None):
        if muliply is None:
            self.value = self.owner_builder.data_source[self.key]
        else:
            self.value = float(self.owner_builder.data_source[self.key]) * muliply
        return self

    def build(self):
        """
        Builds the result display
            if value is str or none then just pass the values
        :return: the builded PhysicalValue
        """
        if self.value is None or isinstance(self.value, str):
            return self.key, self.value
        else:
            return self.key, (('%.' + str(self.precision) + 'f %s') % (self.value,
                                                                       self.unit if self.unit is not None else ''))

    def append(self):
        self.owner_builder.items.append(self.build())
        return self.owner_builder


class AdditionalCalculationBuilder(object):
    """
    Build additional calculation data source
    """

    def __init__(self, data_source=None, items=[], precision=3):
        self.items = items
        self.data_source = data_source
        self.precision = precision

    def __repr__(self):
        return str({
            'items': self.items,
            'precision': self.precision
        })

    def __str__(self):
        return json.dumps(self.build(), indent=4, sort_keys=True)

    def set_data_source(self, data_source):
        self.data_source = data_source
        return self

    def set_precision(self, precision):
        self.precision = precision
        return self

    def append(self, key):
        self.items.append((key, self.data_source[key]))
        return self

    def physical_value(self, key):
        return PhysicalValueBuilder(owner_builder=self, key=key, precision=self.precision)

    def build(self):
        return OrderedDict(self.items)


class MeasurementSession(object):

    def __init__(self, **kwargs):
        self.data = dict(**kwargs)
        self.tick_index = 0

    def __repr__(self):
        return str(self.keys())

    def __str__(self):
        return str(self.data)

    def new_variable(self, key):
        self.data[key] = []
        return self

    def declare(self, **kwargs):
        for key in kwargs:
            value = kwargs[key]

            data_array_for_initialization = []
            if value is not None:
                if isinstance(value, list) or isinstance(value, tuple):
                    data_array_for_initialization = [] + value
                else:
                    data_array_for_initialization = [value]

            self.data[key] = data_array_for_initialization
            return self

    def tick(self, **kwargs):
        for key, value in kwargs.items():
            try:
                self.data[key].append(value)
            except KeyError as e:
                if self.tick_index - 1 > 0:
                    prepended_values = [None] * self.tick_index - 1
                else:
                    prepended_values = []
                prepended_values.append(value)
                self.data[e.args[0]] = prepended_values

        self.tick_index = self.tick_index + 1
        return self

    def average(self, key):
        data_array = self.data[key]
        return sum(data_array) / len(data_array)

    def close(self):
        for key in self.data.keys():
            self.data[key] = []


class FftMeasureExportMixin(object):
    export_type = 'FFTSPECTRUM'
    # export_header_labelmap = 'fft_spectrum'
    # export_header_keys_blacklist = [
    #     'period',
    #     'auto_export',
    #     'avg_f',
    #     'avg_mode_f',
    #     'avg_stat',
    #     'avg_time_f',
    #     'interval',
    #     'ip_addr_f',
    #     'k_factor',
    #     'port_f',
    #     'ref_level_f',
    #     'tracemode_f',
    #     'vbw_f',
    #     'vbw_mode_f'
    # ]
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'frequency_f': 4,
        'avg_time_f': 5,
        'avg_mode_f': 6,
        'span_f': 7,
        'window_f': 8,
        'obw': 9,
        'start_f': 10,
        'stop_f': 11,
        'no_val_f': 12,
        'delay_time': 13
    }


class MeasureService(LoggableMixin):
    # TODO: ezt használni minden mérésnél
    # A vizualizalt adatok idobelyegenek formatuma
    TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M:%S'

    DELTA_EPSILON = 0.001

    # Data calculation precision
    DATA_PRECISION = 0

    # Key of the context, which store the plotted data
    DATA_ATTRIBUTE_IN_RESULT = 'data'

    # Dictionary to map environments to fmeter modules
    module_env_map = {
        'development': 'development',
        'deployment': 'production',
        'staging': 'production',
        'production': 'production'
    }

    # Default precision of additional calculations
    ADDITIONAL_CALCULATION_PRECISION = 6
    # Default precision of displayed equipment parameters
    EQUIPMENT_PARAMETER_DISPLAY_PRECISION = 3

    labels_for_chart = None
    equipment = None
    equipment_db = None
    name = None
    measure = None
    measure_run = None
    measure_schedule = None
    measure_results = None
    config = None
    equipment_params = None
    equipment_params_json = None
    SHIFT_NUMBER = 107.0
    data_target_len = 500
    is_working = False
    inst_alert = "Normal"

    # Kapcsolódó mérés nevek
    related_equipments = None
    # Idő kulcs
    time_key = 'interval'

    # Filetype field of the export header
    export_type = 'UNKNOWN'
    # Labelmap key for special labelmap for export header
    export_header_labelmap = None
    # Input parameter list which NOT populated in export header
    export_header_keys_blacklist = []
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'start_f': 4,
        'stop_f': 5,
        'antenna': 6,
        'rbw_f': 7,
        'level_units': 8,
        'date': 9,
        'no_val_f': 10,
        'sweep_time': 11,
        'det_f': 12
    }

    EXPORT_IMAGE_MARGIN_TOP = 100
    EXPORT_IMAGE_MARGIN_LEFT = 100
    EXPORT_IMAGE_MARGIN_RGHT = 100
    EXPORT_IMAGE_MARGIN_BOTTOM = 100

    # Ervenyben levo riasztasok
    alerts = []

    def __init__(self, frontend_enabled=True, equipment_entity=None):

        super().__init__()

        self.frontend_enabled = frontend_enabled

        self.logger.warning("Initializing measure definition '%s'", self.name)

        if equipment_entity is None:
            self.equipment_db = db_session.query(EquipmentModel).filter_by(slug=self.name).one()
        else:
            self.equipment_db = equipment_entity
        self.logger.info('Attach "%s" service to equipment[%s]' % (self.name, self.equipment_db.id))

        self.logger.info("Load equipment %s from database" % self.name)

        self.terminated = False

    def __str__(self):
        return "<MeasureService[%s]>" % self.name

    def resolve_minor_configurations(self, run: MeasureRun) -> None:
        """
        Egyeb a meres konfiguracio feloldasahoz szukseges lepesek, peldaul seged meres konfiguracio asszociacioja
        :param run: Meresi futas
        :return:
        """
        pass

    @property
    def distinguised_name(self):
        """
        Textual id of the queue.
        :return:
        """
        return self.name

    @property
    def input_parameters(self):
        """
        Input parameter list to display in the socket stream.
        :return:
        """
        return [{**{'name': k}, **v} for k, v in self.get_label_value_map().items()]

    def output_parameters(self, results):
        """
        Output parameter list to display in the socket stream.
        :param results:
        :return:
        """
        additional_calculation = LabelMap.get_label_value_map('additional_calculations',
                                                              self.get_additional_calculation(results))
        return [{**{'name': k}, **v} for k, v in additional_calculation.items()]

    @property
    def presentation(self):
        return [
            dict(
                id='chart',
                slug=self.name,
                result_name=self.client_result_name,
                handler_name=self.client_handler_name,
                data_key='data',
                labels_key='labels',
                horizontal_title=self.horizontal_title,
                vertical_title=self.vertical_title,
                additional_label=self.additional_label,
                horizontal_unit='s',
                vertical_unit='s',
            )
        ]

    def set_measure(self, measure: MeasureModel):
        self.logger.info("Setting measure[%s] %s in measure definition" % (measure.id, measure.name))
        self.measure = measure

    def get_related_services(self):
        """
        A méréshez kapcsolt egyéb mérések lekérése
        :return:
        """
        related_services = dict()
        if self.related_equipments is not None:
            for related_equipment in self.related_equipments.keys():
                related_services[related_equipment] = kernel.service(related_equipment)
        return related_services

    def get_related_measure_foreign_key(self, related_measure_service_name):
        if self.related_equipments is not None:
            if related_measure_service_name in self.related_equipments and self.related_equipments[
                related_measure_service_name] is not None:
                return self.related_equipments[related_measure_service_name]
        else:
            return related_measure_service_name + '_id'

    def get_related_form_factories(self):
        related_services = dict()
        if self.related_equipments is not None:
            for related_equipment in self.related_equipments:
                related_services[related_equipment] = kernel.service(related_equipment + '_form_factory')
        return related_services

    def _get_current_module_by_environment(self):
        return self.module_env_map[app.kernel().environment]

    def get_equipment(self):
        if self.equipment is None:
            self.logger.info("%s Try to load equipment %s scripts" % (app.kernel().environment, self.name))

            importlib.import_module('equipments.' + self._get_current_module_by_environment() + '.' + self.name)
            equipment_name = self.name + '_eq'
            # equipment_name='adam_relay'
            self.equipment = kernel.service(equipment_name)  # type: Equipment

            self.logger.info("Import equipment %s to measurement deifinition %s" % (equipment_name, self.name))
        return self.equipment

    def get_is_working(self):
        return self.is_working

    def get_alert_level(self):
        return self.inst_alert

    def set_working(self, status):

        self.logger.warning("now setting work status of: %s to :%s", self.name, status)
        # print("set working start")
        self.is_working = self.equipment_db.is_working = status
        # print("set working 1")
        self.equipment_db = db_session.merge(self.equipment_db)
        # print("set working 2")
        db_session.commit()
        # print("set working 3")

    def config_equipment(self, parameters):
        self.logger.warning("Configure equipment in measure %s: %s" % (self.name, parameters))
        if self.get_is_working():
            raise MeasureException(message=('Equipment %s is busy.' % self.name))
        self.set_working(True)
        self.labels_for_chart = None
        self.update_measure_config(parameters)
        self.save_measure_run()

        equipment = self.get_equipment()  # type: Equipment
        equipment.config(parameters)
        self.set_working(False)

        self.terminated = False
        equipment.terminated = False

        if self.related_equipments is not None:
            for related_equipment in self.related_equipments.keys():
                kernel.service(related_equipment).get_equipment().terminated = False

    def _to_camel_case(self, s):
        return re.sub('_([A-Za-z])', lambda match: match.group(1).upper(), s[0].upper() + s[1:])

    @property
    def client_handler_name(self):
        """
        Kliensoldali adat socket kliens JS osztály
        :return:
        """
        return self._to_camel_case(self.name) + 'MeasureHandler'

    @property
    def client_result_name(self):
        """
        Kliens oldali eredmények JS osztály
        :return:
        """
        return self._to_camel_case(self.name) + 'MeasureResult'

    def get_schedule(self):

        self.logger.info('Get schedule %s' % self.measure.id)
        # sch = Schedule.query.get((self.measure.id))
        # start=str(sch.start_date)

        measure_keys = db_session.query(Schedule).filter_by(measure_id=self.measure.id).all()
        self.logger.info('Measurement %s keys: %s' % (self.measure.name, measure_keys))

        i = 0

        act = time.time()

        while True:
            try:

                self.logger.info('act time: %s' % act)
                self.logger.info('Measurement id: %s' % measure_keys[i].id)
                self.logger.info('Measurement start %s' % measure_keys[i].start_date)

                start_time = str(measure_keys[i].start_date)
                start = calendar.timegm(time.strptime(start_time, '%Y-%m-%d  %H:%M:%S'))
                start_relative = float(str(start))
                self.logger.debug('relative start:' + str(start_relative))
                diff_time = act - start_relative
                if i == 0:
                    sch_diff = diff_time
                    start_sch = start_relative
                    time_norm = str(measure_keys[i].start_date)

                if diff_time <= sch_diff and diff_time >= 0:
                    sch_diff = diff_time
                    start_sch = start_relative
                    time_norm = str(measure_keys[i].start_date)

                # print('measure sch id:' + str(self.measure_schedule.id))


            except IndexError as e:
                self.logger.warning('Schedule loop %s broken' % i)
                break
            i += 1

        self.logger.info('Measurement schedule difference final: %s' % diff_time)
        self.logger.info('Measurement schedule difference final: %s' % sch_diff)
        self.logger.info('Measurement schedule start final: %s' % start_relative)
        self.logger.info('Measurement schedule start norm final: %s' % time_norm)

        time_sch = str(time_norm)

        self.logger.info('Measurement schedule act_time: %s' % time_sch)

        return time_sch

    def get_sch_type(self):
        self.logger.info('Measurement id: %s' % self.measure.id)
        # sch = Schedule.query.get((self.measure.id))
        # start=str(sch.start_date)

        measure_keys = db_session.query(Schedule).filter_by(measure_id=self.measure.id).all()
        self.logger.info('Measurement %s keys: %s' % (self.measure.name, measure_keys))

        i = 0
        while True:
            try:
                act = time.time()

                self.logger.info('act time:' + str(act))
                self.logger.info('meresi id' + str(measure_keys[i].id))

                self.logger.info('meresi start' + str(measure_keys[i].start_date))

                start_time = str(measure_keys[i].start_date)
                start = calendar.timegm(time.strptime(start_time, '%Y-%m-%d  %H:%M:%S'))
                start_relative = float(str(start))
                kernel.app.logger.info('relative start:' + str(start_relative))
                diff_time = act - start_relative
                if i == 0:
                    sch_diff = diff_time
                    start_sch = start_relative
                    time_norm = start_time
                    run_type = str(measure_keys[i].run_type)

                if diff_time <= sch_diff and diff_time >= 0:
                    sch_diff = diff_time
                    time_norm = start_time
                    run_type = str(measure_keys[i].run_type)


                # print('measure sch id:' + str(self.measure_schedule.id))
                self.logger.info('sch difference' + str(diff_time))
                self.logger.info('sch difference' + str(sch_diff))
                self.logger.info('sch start' + str(start_relative))
                self.logger.info('sch start norm' + str(time_norm))

            except(IndexError):
                self.logger.warning('Schedule type loop %s broken' % i)
                break
            i = i + 1

        self.logger.info('Measurement schedule final sch start: %s' % start_relative)
        self.logger.info('Measurement schedule final sch start norm: %s' % time_norm)
        self.logger.info('Measurement schedule type: %s' + run_type)

        return run_type

    def get_config(self, measure_id):
        """
        Get measurement configuration JSON from the database
        :param measure_id:
        :return:
        """
        return db_session.query(MeasureModel).get(measure_id).configuration

    # TODO: eltávolítás, get_config metódus használata
    def get_esmb_config(self, esmb_id):
        self.esmb_id = esmb_id
        conf_row = MeasureModel.query.get((self.esmb_id))
        conf_res = (conf_row.config)

        return conf_res

    # TODO: eltávolítás, get_config metódus használata
    def get_ek_config(self, ek_id):
        self.ek_id = ek_id
        conf_row = MeasureModel.query.get((self.ek_id))
        conf_res = (conf_row.config)

        return conf_res

    def get_label_value_map(self):
        self.logger.debug("Getting label value map, in measurement %s" % self.name)
        return LabelMap.get_label_value_map(self.equipment_db.slug, jsonpickle.decode(self.measure.config))

    def calculate_chunk_len(self, data_len):

        # print('data len:'+str(data_len)+','+str(self.config['stop_f'])+','+str(self.config['start_f']))
        if 'step' not in self.config or 'data_chunks_len' not in self.config:
            self.config['step'] = round(
                (float(self.config['stop_f']) - (float(self.config['start_f']))) / (data_len - 1), 4)

            # print('act calc step:'+str(self.config['step']))

            if data_len < self.data_target_len * 2:
                self.config['data_chunks_len'] = 1
            else:
                self.config['data_chunks_len'] = ceil(data_len / self.data_target_len)

        self.logger.warning(
            "Calculating chunk length in measurement %s: config.data_chunks_len=%s, data_target_len=%s, config.step=%s" % (
                self.name,
                self.config['data_chunks_len'],
                self.data_target_len,
                self.config['step']
            ))

    def get_labels_for_chart(self):
        self.logger.debug("Getting labels for charts in measurement %s" % self.name)
        if self.labels_for_chart is None:
            data_len = self.config['no_val_f']
            if data_len < self.data_target_len * 2:
                # kevés adatnál, nincs chunk
                self.labels_for_chart = [
                    int(self.config['start_f']) + (x * self.config['step'] * self.config['data_chunks_len'])
                    for x in range(data_len)]
            else:
                # sok adatnál, chunk
                self.labels_for_chart = [
                    int(self.config['start_f']) + (x * self.config['step'] * self.config['data_chunks_len'])
                    for x in range(0, int(ceil(data_len / self.config['data_chunks_len'])))]

        return self.labels_for_chart

    def chunks(self, l, n):
        """Yield successive n-sized chunks from l."""
        self.logger.debug("Yielding chunks from measurement: %s" % self.name)
        for i in range(0, len(l), n):
            yield l[i:i + n]

    def get_additional_calculation(self, **kwargs):
        return {}

    def get_indicators(self, **kwargs):
        return {}

    @staticmethod
    def do_calculation(value, k_factor, shift_number):
        return round(float(shift_number) + float(k_factor) + float(value), 6)

    @property
    def queue_socket_name(self):
        return 'm_%s_status' % self.name

    @property
    def process_socket_name(self):
        return 'm_%s_status' % self.name

    @property
    def live_socket_name(self):
        return 'process_queue_%s' % self.name

    def emit_data(self, **kwargs):
        socket = app.kernel().socketio
        socket.emit(self.queue_socket_name, kwargs)

    def emit_live(self, **kwargs):
        socket = app.kernel().socketio
        socket.emit(self.live_socket_name, kwargs)

    def emit_queue_change(self, queue_handler):
        socket = app.kernel().socketio

        self.logger.debug('Queue[%s] emit changes: running %s, count of waiting jobs %s' % (
            self.name, queue_handler.running_job, len(queue_handler.queue)))

        emit_queue = list(queue_handler.queue)
        emit_queue.reverse()
        que_id = str(db_session.query(EquipmentModel).get(self.measure.equipment.id).que_id)

        #print('act measure eq:' + str(que_id))

        socket.emit('process_queue_' + que_id, dict(
            running_job=queue_handler.running_job,
            queue=emit_queue
        ))

    def save_result(self, data, chart_data, additional_calculation):
        self.logger.info("%s saving results for run[%s]" % (self.name, self.measure_run_id))

        mr = MeasureResult()
        mr.created_at = datetime.now()
        # FIXME: miért nem az entitás property-ja kodolja?
        mr.results = jsonpickle.encode(data)
        # FIXME: miért nem az entitás property-ja kodolja?
        mr.chart_data = jsonpickle.encode(chart_data)

        mr.additional_calculation = additional_calculation

        mr.measure_run_id = self.measure_run_id
        self.logger.info('measure run id:' + str(mr.measure_run_id))
        db_session.add(mr)
        # m2.measure_results.append(mr)
        db_session.commit()
        # db_session.flush()

        return mr

    def initialize_variables(self, **kwargs):
        self.logger.info(
            "Initializing global variables for %s: %s" % (self.name, json.dumps(kwargs, indent=4, sort_keys=True)))

        # for key in kwargs.keys():
        #     variable = GlobalVar()
        #     variable.value = kwargs[key]
        #     variable.k_factor = kwargs[key]
        #     db_session.add(variable)
        #     db_session.commit()
        #     db_session.close()

    def save_globals(self, **kwargs):
        self.logger.info("Saving globals for %s: %s" % (self.name, json.dumps(kwargs, indent=4, sort_keys=True)))

        # readable_kwargs = LabelMap.get_label_value_map('variables', kwargs)

        for key, mapped_value in kwargs.items():
            variable = db_session.query(GlobalVar).filter_by(slug=key).one()
            # variable.name = mapped_value.label
            variable.value = mapped_value
            # TODO: remove after deprecation
            variable.k_factor = mapped_value
            db_session.commit()

    def save_measure_run(self):
        run = MeasureRun()
        run.start_at = datetime.now()
        run.measure_id = self.measure.id
        run.parameters = self.equipment_params
        db_session.add(run)
        db_session.commit()

        self.measure_run_id = run.id
        self.logger.info("%s saving the measure run[%s]" % (self.name, self.measure_run_id))

    def update_measure_config(self, config):

        measure_config = config

        for key in self.measure.configuration:
            measure_config[key] = self.measure.configuration[key]

        self.logger.warning("Updating measure config in measurement[%s] with %s -> %s = %s" % (
            self.name,
            json.dumps(self.measure.configuration, indent=4, sort_keys=True),
            json.dumps(config, indent=4, sort_keys=True),
            json.dumps(measure_config, indent=4, sort_keys=True)
        ))

        # self.measure.configuration = measure_config
        self.config = measure_config

        # db_session.merge(self.measure)
        # db_session.commit()

    def do_measure(self, queue_handler):

        # self.terminated = False;

        socket = app.kernel().socketio

        self.session = MeasurementSession()
        self.session.new_variable('raw').new_variable('chart')

        try:

            self.pre_process(measure_session=self.session)

            start_status_data = self.map_start_status(
                status='start',
                measure_run_id=self.measure_run_id
            )

            self.emit_data(**start_status_data)

            kernel.app.logger.info("Doing MeasureService in measurement %s" % self.name)

            if self.get_is_working():
                raise MeasureException('Equipment %s is busy.' % self.name)
            self.set_working(True)

            measure_dataset = self.run()

            if measure_dataset is None:
                self.logger.error('Empty dataset')
                return
            for row in measure_dataset:

                if self.terminated:
                    return

                try:
                    # Adatok grafikonhoz optimalizálása
                    optimized_chart_data = self.optimize_data_for_chart(**row)
                    self.logger.debug('act opt chart data:' + str(optimized_chart_data))

                    self.process(**{
                        **row,
                        **optimized_chart_data
                    })

                    # Adatok leképzése a vizualizációhoz
                    chart_data = self.map_chart_data(**{
                        **row,
                        **optimized_chart_data,
                        # **self.session.data
                    })

                    # Egyéb számítások

                    calculation = self.get_additional_calculation(**chart_data)
                    indicators = self.get_indicators(**chart_data)
                    # Adatok felcímkézése
                    readable_calculation = LabelMap.get_label_value_map('additional_calculations', calculation)
                    readable_indicators = LabelMap.get_label_value_map('indicators', indicators)

                    # Adatok mentése

                    result = self.save_result(
                        data=row,
                        chart_data=chart_data,
                        additional_calculation=readable_calculation
                    )

                    # Élő adat előállítása
                    live_data = self.map_live_data(**dict(
                        **chart_data,
                        additional_calculation=readable_calculation,
                        indicators=readable_indicators,
                        measure_run_id=self.measure_run_id,
                        result_id=result.id,
                    ))



                    # Riasztasok - tolerancia dontes

                        #perform limit processing on normal way
                    self.process_alerts(
                            equipment=self.equipment_db,
                            measure=self.measure,
                            run=self.measure_run,
                            result=result,
                            context=live_data,
                            alerts=self.alerts,
                            data_attribute=self.DATA_ATTRIBUTE_IN_RESULT
                        )

                    # Élő továbbítása a UI felé
                    socket.emit('m_' + self.name, live_data)
                    # Státusz továbbítása
                    self.emit_queue_change(queue_handler=queue_handler)
                    self.logger.debug('live datas: %s', str(live_data))
                    #self.after_measure(**live_data)

                except (CommunicationError, OpenError) as ex:
                    db_session.add(EventLog(
                        timestamp=datetime.now(),
                        message=str(ex),
                        measure_id=self.measure.id,
                        equipment_id=self.equipment_db.id
                    ))
                    db_session.commit()

                except MeasureException as e:
                    db_session.add(EventLog(
                        timestamp=datetime.now(),
                        message=str(e),
                        measure_id=self.measure.id,
                        equipment_id=self.equipment_db.id
                    ))
                    print('Meas exception occurd add into event log')
                    db_session.commit()
                    socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
                finally:
                    eventlet.sleep(self.DELTA_EPSILON)

            self.post_process(measure_session=self.session)

            self.export()

            end_status_data = self.map_end_status(status='stop')
            self.emit_data(**end_status_data)
            eventlet.sleep(self.DELTA_EPSILON)

        except (CommunicationError, OpenError) as ex:
            db_session.add(EventLog(
                timestamp=datetime.now(),
                message=str(ex),
                measure_id=self.measure.id,
                equipment_id=self.equipment_db.id
            ))
            db_session.commit()

        except MeasureException as e:
            db_session.add(EventLog(
                timestamp=datetime.now(),
                message=str(e),
                measure_id=self.measure.id,
                equipment_id=self.equipment_db.id
            ))
            print('Meas exception occurd add into event log')
            db_session.commit()
            kernel.app.logger.warning('An error occured in equipment %s, measure step skipped' % self.name)
            kernel.app.logger.error(str(e))
            self.emit_data(
                status='error',
                errors={'global': e.args[0]}
            )
        except KeyError as e:
            message = 'Hiba a "%s" mérési szkriptben: nem található a "%s" token' % (self.name, str(e))
            kernel.app.logger.error(message)
            traceback.print_exc()
            socket.emit('std_err', dict(message=message, traceback=traceback.format_exc()))
        except BaseException as e:
            kernel.app.logger.warning('An error occured in equipment %s, measure step skipped' % self.name)
            traceback.print_exc()
            kernel.app.logger.error(str(e))
            socket.emit('std_err', dict(message=str(e), traceback=traceback.format_exc()))
        finally:
            self.session.close()
            self.measure = None
            self.set_working(False)
            eventlet.sleep(self.DELTA_EPSILON)

    def run(self):
        return self.get_equipment().measure(self.equipment_params)

    def export(self, to_zip=True):
        kernel.app.logger.info("Exporting in measurement %s" % self.name)
        if 'auto_export' not in self.config:
            self.config['auto_export'] = False
            self.logger.warking("Now in export of measurement %s contignues in base" % self)
        if self.config['auto_export']:
            from app.exporters.base_measurement import BaseMeasurementExport
            export = BaseMeasurementExport(self.measure_run_id)
            export.run_export(None, to_zip)

    def schedule_immediately(self, measure_entity):
        """
        Immediately scheduled measurement.

        :param measure_entity: MeasureService model
        :return: Scheduler instance
        """
        if app.kernel().app.config['DISABLE_SCHEDULER'] == True or app.kernel().app.config['DISABLE_MEASURE'] == True:
            raise DisableFunctionException()

        schedule_data = {
            # FIXME: Ez meg megint itt mi? Format és parse ugyanarra?
            'run_date': datetime.strptime(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), '%Y-%m-%d %H:%M:%S'),
            'type': 'date'
        }

        scheduler = Scheduler()
        scheduler.set_measure(measure_entity)
        scheduler.set_measure_time(measure_entity.run_time)
        scheduler.set_immediate_run_type()
        scheduler.set_schedule_data(schedule_data)

        if self.related_equipments is not None:
            for eq_name in self.related_equipments.keys():
                rel_measure_entity = db_session.query(MeasureModel).get(
                    measure_entity.configuration[self.related_equipments[eq_name]])

                rel_scheduler = Scheduler()
                rel_scheduler.set_measure(rel_measure_entity)
                rel_scheduler.set_measure_time(
                    rel_measure_entity.run_time)  # TODO mérés időtartamának számítása / becslése
                rel_scheduler.set_schedule_data(schedule_data=schedule_data)
                rel_scheduler.schedule()

        scheduler.schedule()
        self.logger.info("'%s' measurement scheduled: %s." % (self.name, schedule_data))
        return scheduler

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        """
        Generate export data line from a MeasureResult entity.

        Need to be overridden on special exports.
        :param measure_result:
        :return:
        """
        data = measure_result.data

        return [self._convert_timestamp(data['time'])] + data['result']

    def generate_export_from_marker(self, measure_result: MeasureResult):
        """
        Generate list if the markers.
        :param measure_result:
        :return:
        """
        markers_of_a_result = []
        for marker in measure_result.markers:
            if marker is not None:
                markers_of_a_result.append([
                    str(marker['text']),
                    str(marker['title']),
                    str(marker['label'])
                ])
        return markers_of_a_result

    @property
    def export_labelmap_key(self):
        return self.name if self.export_header_labelmap is None else self.export_header_labelmap

    @staticmethod
    def _is_float(string_to_test):
        try:
            float(string_to_test)
            return True
        except ValueError:
            return False

    def strip_unit(self, value):
        if isinstance(value, str):
            try:
                tokens = value.split(' ')
                if self._is_float(string_to_test=tokens[0]):
                    return float(tokens[0])
                else:
                    return float(tokens[1])
            except BaseException as e:
                self.logger.warning('Could not parse marker value to strip unit: %s' % value)
                traceback.print_exc()
                return 0.0
        else:
            return value

    def map_markers(self, index, marker):
        return [
            str(index),
            str(marker['title']),
            str(marker['label']),
            str(marker['text']),
        ]

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        """
        Generate export header from a MeasureRun entity.

        Need to be overridden on special exports.
        :param workstation:
        :param measure_run:
        :return:
        """
        header_configuration = {
            'export_type': self.export_type,
            'location_name': workstation.location_name.upper(),
            'latitude': '%sN' % workstation.latitude,
            'longitude': '%sE' % workstation.longitude,
            'date': measure_run.start_at.strftime("%Y-%m-%d")
        }

        header_map = LabelMap.get_label_value_map('base_export_header', header_configuration)

        # Make input paramters displayable in export header
        if self.equipment_param_keys is not None:
            # Create labelmap based on service name, if 'export_header_labelmap' not present
            current_labelmap_key = self.export_labelmap_key

            self.logger.info('Resolve labelmap[%s] for export measurement[%s]' % (current_labelmap_key, self.name))

            current_measure_configuration = measure.configuration
            current_measure_configuration['level_units'] = 'dBuV/m'

            input_data_map = LabelMap.get_label_value_map(current_labelmap_key, current_measure_configuration)
            summarized_input_data_map = input_data_map

            for measure_service_name, measure_service in self.get_related_services().items():
                related_measure_model = db_session.query(MeasureModel).get(
                    current_measure_configuration[self.related_equipments[measure_service.name]])

                related_measurement_input_data_map = measure_service.generate_export_header(
                    workstation=workstation,
                    measure=related_measure_model,
                    measure_run=measure_run,
                    antenna=antenna
                )

                summarized_input_data_map = {
                    **summarized_input_data_map,
                    **related_measurement_input_data_map
                }

            # Remove input keys from the blacklist
            for k in self.export_header_keys_blacklist:
                input_data_map.pop(k, None)

            header_map = {
                **summarized_input_data_map,
                **header_map
            }

            self.logger.debug('Generated header: %s' % json.dumps(header_map, indent=4, sort_keys=True))

        if self.export_labelmap_key is not None:
            self.logger.info('Order header for export measurement[%s]' % self.name)
            fields = []
            for key in self.export_header_order_map.keys():
                try:
                    fields.append((key, header_map[key],))
                except KeyError as e:
                    self.logger.warning('Key "%s" not exsists in the header mapping: %s' % (
                        str(e),
                        list(header_map.keys())
                    ))

            ordered_fiels = sorted(fields, key=lambda field: self.export_header_order_map[field[0]])
            return OrderedDict(ordered_fiels)
        else:
            return header_map

    def _header_map_scale_divide(self, map, attibute_name, scale, precision=None):
        value = map[attibute_name]['value'] / scale
        map[attibute_name]['value'] = str(
            math.trunc(math.ceil(value)) if precision is None else '%.*f' % (precision, value))
        return map[attibute_name]['value']

    def _calculate_actual_value(self, measure_result: MeasureResult, k_factor, value: float, default=0.0) -> str:
        """
        Calculate the actually displayed value.
        :param value:
        :return:
        """
        result = None

        # TODO: ez és a strip elhagyható, ha normálisan, számokkal ábrázolunk
        try:
            current_value = float(value) + float(k_factor) + self.SHIFT_NUMBER
            # TODO not work: result = math.ceil(current_value)
            result = (current_value)
        except ValueError as e:
            self.logger.warning('Wrong input in export stream: "%s"' % str(e))
            result = default
        except BaseException as e:
            self.logger.error(str(e))
        finally:
            return self._convert_data(value=current_value)

    def _convert_data(self, value):
        return ('%.' + str(self.DATA_PRECISION) + 'f') % value

    def _convert_data_safe(self, data: dict, key):
        """
        Megadott preciziora konvertalja a map egyik erteket, vagy hibas kulccsal ter vissza
        :param data:
        :param key:
        :return:
        """
        try:
            return self._convert_data(data[key])
        except KeyError as e:
            return 'Hiányzó adat tulajdonság "%s"' % e

    def _convert_timestamp(self, ts):
        """
        Convert timestamp to time format
        :param ts:
        :return:
        """
        return datetime.fromtimestamp(ts).strftime('%Y.%m.%d %H:%M:%S.%f')[:-4]

    def create_additional_calculation_builder(self, data_source):
        return AdditionalCalculationBuilder(
            data_source=data_source,
            items=[],
            precision=self.ADDITIONAL_CALCULATION_PRECISION
        )

    def process(self, **kwargs):
        # Adatok mentése a sessionbe.
        self.session.tick(**kwargs)

    def pre_process(self, measure_session: MeasurementSession):
        """
        Pre processing steps after a measurement run
        :param measure_session: Currently executed MeasureRun
        :return:
        """
        pass

    def post_process(self, measure_session: MeasurementSession):
        """
        Post processing steps after a measurement run
        :param measure_session: Currently executed MeasureRun
        :return:
        """
        pass

    def map_start_status(self, **kwargs):
        """
        Map start status
        :param kwargs: Values should be mapped.
        :return: Dictionary to emit queue status change
        """
        return dict(
            # status='start',
            **kwargs
        )

    def map_end_status(self, **kwargs):
        """
        Map end status
        :param kwargs: Values should be mapped.
        :return: Dictionary to emit queue status change
        """
        return dict(
            # status='stop',
            # TODO: jo helyen van-e?
            measure_id=self.measure.id,
            **kwargs
        )

    def map_chart_data(self, **kwargs):
        """
        Map data for visualization
        :param kwargs: Values should be mapped.
        :return: Dictionary to emit queue status change
        """
        self.logger.debug('Visualize data %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        return kwargs

    # TODO: refactor and remove
    def map_live_data(self, **kwargs):
        """
        Map data for visualization
        :param kwargs: Values should be mapped.
        :return: Dictionary to emit queue status change
        """
        self.logger.debug('Stream data %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        return kwargs

    def dict_without_keys(self, d: dict, keys: list) -> dict:
        return {k: v for k, v in d.items() if k not in keys}

    def optimize_data_for_chart(self, **kwargs):
        self.logger.debug('Aggregate data %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        return kwargs

    def close(self):

        self.logger.debug('Close measurement %s' % (self.name))

        if self.related_equipments is not None:
            for related_equipment in self.related_equipments.keys():
                kernel.service(related_equipment).close()

        self.set_working(False)
        self.terminated = True
        self.get_equipment().terminate_delay()
        self.emit_data(status='stop')

    def generate_export_columns(self, measure, measure_run, workstation, items):
        return None



    def graph_title(self, measure: MeasureModel, equipment: EquipmentModel, timestamp=""):
        jsonable_cnfg = (json.loads(measure.config))



        try:
            try:
                rec_freq=jsonable_cnfg['receiver_frequency_f']
            except:
                rec_freq=jsonable_cnfg['frequency_f']


            print('curr rec freq:'+str(jsonable_cnfg))
            add_title=';Frequency:'+str(rec_freq)+str(' Hz')+';BW:'+str(jsonable_cnfg['bw_f'])+str(' Hz')
        except:
            add_title=''


        return '%s: %s %s %s' % (equipment.name, measure.name, timestamp, add_title)

    @property
    def additional_label(self):
        return ''

    @property
    def horizontal_title(self):
        return 'Idő'

    @property
    def vertical_title(self):
        return ''


    @property
    def horizontal_unit(self):
        return ''

    @property
    def vertical_unit(self):
        return 'dBuV/m'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()
        pass

    def apply_vertical_axis(self, figurine):
        # figurine.autofmt_ydate()
        pass

    def get_representable_value(self, value, time_zero=None):
        try:
            if isinstance(value, str):
                tokens = value.split(' ')
                if self._is_float(string_to_test=tokens[0]):
                    return float(tokens[0])
                else:
                    return float(tokens[1])
            else:
                return float(value)
        except ValueError as e:
            print(e)
            return self.interpolated_timestamp(value, time_zero)

    def interpolated_timestamp(self, value, create_date: datetime):
        return datetime.strptime(value,
                                 self.TIMESTAMP_FORMAT)  # (create_date - datetime.strptime(value, self.TIMESTAMP_FORMAT)).total_seconds()

    def flatten_interval(self, start, count, step):
        """
        (0, 4, 0.25) -> [0, 0.25, 0.5, 0.75, 1.0]
        :param start:
        :param count:
        :param step:
        :return:
        """
        result = list(self.frange(start, count, step))
        return result

    def frange(self, x, count, step):
        index = 0
        while index < count:
            yield str(x)
            x += step
            index += 1

    def stop_frequency_from_center_and_span(self, configuration) -> float:
        """
        (center, span) -> stop
        :param configuration:
        :return:
        """
        return float(configuration['frequency_f']) + (int(configuration['span_f']) / 2)

    def start_frequency_from_center_and_span(self, configuration) -> float:
        """
        (center, span) -> start

        :param configuration:
        :return:
        """
        return float(configuration['frequency_f']) - (int(configuration['span_f']) / 2)

    def list_prepend_nones(self, count=0) -> list:
        """
        (3) -> [None, None, None]
        :param count:
        :return:
        """
        return list(['' for x in range(0, count - 1, 1)])

    def generate_plot(self, measure_result: MeasureResult, ax):
        points = measure_result.visualization_data['data']

        x_values = [self.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [self.get_representable_value(p['y'], measure_result.created_at) for p in points]

        ax.plot(x_values, y_values)

    def process_alerts(self, context, alerts, data_attribute='data', equipment: EquipmentModel = None, measure=None,
                       run=None, result=None):
        """
        Riasztasok ervenyessegenek eldontese
        :param context: Aktualis meresi kontextus
        :param alerts: Riasztasok listaja
        :return:
        """
        #print('GET into proc alert, curr alerts:'+str(alerts))
        for alert in alerts:
            #print('CURR alert type:' + str(alert.wo_chart))

            try:
                alert_status = alert.tolerance_decision(
                    parameters=self.config,
                    data=context
                )

                self.log_event(
                    message=str(alert),
                    equipment_id=equipment.id if equipment is not None else None,
                    measure_id=measure.id if measure is not None else None,
                    run_id=run.id if run is not None else None,
                    result_id=result.id if result is not None else None,
                    alert=alert
                )

                # Aktualis szerviz allapot beallitasa
                self.inst_alert = alert_status

                # Maximum vonal
                maximum = alert.max_limit

                if alert.has_max_limit(parameters=self.config) and alert.wo_chart!=True:
                    if maximum > context['max']:
                        context['max'] = maximum

                    context['data_limit_max'] = [
                        dict(
                            x=context[data_attribute][0]['x'],
                            y=maximum,
                        ),
                        dict(
                            x=context[data_attribute][-1]['x'],
                            y=maximum,
                        )
                    ]
                    self.logger.info('Add maximum limit to chart, %s' % context['data_limit_max'])
                # Minimum vonal
                #TODO do other fun where the diagram calibration not influenced by the limit lines

                minimum = alert.min_limit

                if alert.has_min_limit(parameters=self.config) and alert.wo_chart!=True:
                    #TODO gáz van, valamikor none -al tér vissza
                    try:
                        if float(minimum) < float(context['min']):
                            context['min'] = minimum
                    except TypeError:
                        context['min']=0
                    #print('CURR context:'+str(context))
                    context['data_limit_min'] = [
                        dict(
                            x=context[data_attribute][0]['x'],
                            y=minimum,
                        ),
                        dict(
                            x=context[data_attribute][-1]['x'],
                            y=minimum,
                        )
                    ]
                    self.logger.info('Add minimum limit to chart, %s' % context['data_limit_min'])

            except KeyError as alert_key_error:
                self.logger.error(alert_key_error)
                self.logger.error(context.keys())
                traceback.print_exc()




    def after_measure(self, param):
        pass
