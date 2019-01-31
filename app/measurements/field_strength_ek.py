import datetime
from statistics import median

from app import render_without_request
from app.common import Alert
from app.measurements.base import *
from app.models import Antenna
from app.models import Equipment as Equipment_db


@kernel.service_decorator('field_strength_ek')
class MeasureServiceFieldStrengthEK(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 2

    print("field strength measure class")
    SHIFT_NUMBER = 0
    name = 'field_strength_ek'
    measure_results = []

    equipment_param_keys = [
        "frequency_f",
        "meas_time_f",
        "bw_f",
        "dem_f",
        "interval",
        "period"
    ]

    # Filetype field of the export header
    export_type = 'FIELD_STRENGTH'
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'antenna': 4,
        'frequency_f': 5,
        'bw_f':6,
        'level_units': 7

    }

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'

        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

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
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        #print('curr ip addr:'+str(db_session.query(Equipment_db).get(self.equipment_db.id).board_type_req))
        self.equipment_params['port_ek_f'] =db_session.query(Equipment_db).get(self.equipment_db.id).peeled_addr
        self.equipment_params['serial_args'] = self.equipment_db.port
        self.equipment_params['receiver_frequency_f']=self.config['frequency_f']
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        try:
            self.min_limit = config['min_limit_f'] #todo adaptive handling
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        super().optimize_data_for_chart(**kwargs)

        data = kwargs['result'].strip("\r\n\t")

        return dict(
            chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
            )
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ek")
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
            range=range_value
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('min').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBuV').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)
        return dict(
            labels=self.get_labels_for_chart(),
            config=render_without_request(
                'measurements/' + self.name + '/config_form_static.html',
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
        super().map_chart_data(**kwargs)
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            # labels=self.get_labels_for_chart(),
            begin_time=self.begin_time
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in self.session.data['chart']]
        return dict(
            **kwargs,
            min = min(values),
            max = max(values),
        )

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        header_map['antenna']['value'] = antenna.name
        header_map['frequency_f']['value'] = str(header_map['frequency_f']['value']) + " Hz"
        header_map['bw_f']['value'] = str(header_map['bw_f']['value']) + " OPT"
        header_map['level_units']['value'] = "dBuV"

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result'])]
