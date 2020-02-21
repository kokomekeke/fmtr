import datetime
from statistics import median

from fmeter import render_without_request
from fmeter.common import Alert
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.base import *
from fmeter.models import Antenna


class MeasureServiceFieldStrengthESMB(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 2

    SHIFT_NUMBER = 0
    name = 'field_strength_esmb'
    measure_results = []
    amp_k_fact = 0

    # Filetype field of the export header
    export_type = 'FIELD_STRENGTH'
    # Input parameter list which NOT populated in export header
    export_header_keys_blacklist = [
        'interval',
        'bw_f'
    ]
    export_header_labelmap = 'field_strength_esmb_export'
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'antenna': 4,
        'frequency_f': 5,
        'det_f': 6,
        'interval': 7,
        'period': 8,
        'dem_f': 9,
        'bw_f': 10,
        'divider_f': 11,
        'meas_time_f': 12,
        'level_units':13

    }

    equipment_param_keys = [
        'det_f',
        'interval',
        'period',
        'frequency_f',
        'dem_f',
        'bw_f',
        'divider_f',
        'meas_time_f'
    ]

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self, app=None):
        super().__init__(app=app, frontend_enabled=False)

    @property
    def horizontal_title(self):
        return 'Idő [HH:MM:SS]'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV/m]'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):
        print("configin eq in esmb" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.visa_addr

        self.equipment_params['k_factor'] = db_session.query(Antenna).get(
            self.config['antenna']
        ).calculate_precise_k_factor(self.config['frequency_f'])

        try:
            self.min_limit = config['min_limit_f'] #todo adaptive handling
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        print("optimizing data for chart in esmb")
        data = kwargs['result'].strip("\r\n\t")
        data_limit_min = self.min_limit
        data_limit_max = self.max_limit
        self.amp_k_fact = kwargs['amp_k_fact']
        return dict(
            chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
            ),
            chart_limit_max=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_max
            ),
            chart_limit_min=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_min
            )
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in esmb")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def run(self):
        self.begin_time = datetime.now()
        return super().run()

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))

        values = [float(d['y']) for d in self.session.data['chart']]

        min_value = min(values)
        max_value = max(values)
        median_value = median(values)
        range_value = max_value - min_value

        calculation = dict(
            min=min_value,
            max=max_value,
            median=median_value,
            range=range_value,
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('min').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBuV/m').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)
        return dict(
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html',
                                          shift_number=self.SHIFT_NUMBER,
                                          measure_config=self.get_label_value_map()),
            **base_kwargs
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)
        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        print('act data to chart esmb:' + str(self.session.data['chart_limit_max']))
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            data_limit_max=self.session.data['chart_limit_max'],
            data_limit_min=self.session.data['chart_limit_min'],
            labels=self.get_labels_for_chart(),
            begin_time=self.begin_time
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in self.session.data['chart']]
        print('curr values:' + str(values))
        print('curr max values:' + str(values))
        return dict(
            **kwargs,
            min = min(values),
            max = max(values),
        )

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)
        print('esmb header map:' + str(header_map))
        try:
            header_map['antenna']['value'] = antenna.name
            # Set mapping to detector value
            mapper = TypeLabelMap('det_f')
            detector_value = mapper.get_label(header_map['det_f']['value'], header_map['det_f']['value'])
            header_map['det_f']['value'] = detector_value
            #header_map['interval']['value'] = str(header_map['interval']['value']) + " s"
            header_map['frequency_f']['value'] = str(header_map['frequency_f']['value']) + " Hz"
            header_map['period']['value'] = str(header_map['period']['value']) + " s"
            header_map['meas_time_f']['value'] = str(header_map['meas_time_f']['value']) + " ms"

        except BaseException:
            traceback.print_exc()

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result'])]

    def map_markers(self, index, marker):
        return [
            str(index),
            str(marker['title']),  # Date
            str(self._convert_data(self.strip_unit(marker['label']))),  # Field strength
            str(marker['text']),  # Comment
        ]
