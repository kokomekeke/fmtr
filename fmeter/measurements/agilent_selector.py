from fmeter.measurements.base import *
from datetime import datetime


class MeasureServiceAgilentSELECTOR(MeasureService):
    name = 'agilent_selector'
    SHIFT_NUMBER = 0

    measure_results = []

    equipment_param_keys = [
        'interval',
        'period',
        'ant_addr_first_f',
        'inst_addr_first_f',
    ]

    def __init__(self, app=None):
        super().__init__(app=app, frontend_enabled=False)

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['serial_addr_f'] = self.equipment_db.ip_addr
        super().config_equipment(self.equipment_params)

    @property
    def horizontal_title(self):
        return 'Idő'

    @property
    def vertical_title(self):
        return 'Antenna cím'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    def apply_vertical_axis(self, figurine):
        pass

    def optimize_data_for_chart(self, **kwargs):
        return dict(
            chart=dict(
                x=datetime.fromtimestamp(
                    float(kwargs['time'])
                ).strftime(self.TIMESTAMP_FORMAT),
                y=str(kwargs['result'])
            )
        )

    def get_labels_for_chart(self):
        return []

    def get_additional_calculation(self, **kwargs):
        calculation = dict(
            ant_channel=kwargs.get('ant_channel', ''),
            inst_channel=kwargs.get('inst_channel', ''),
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('ant_channel').set_value('Antenna csatorna: %s' % calculation['ant_channel']).append() \
            .physical_value('inst_channel').set_value('Műszer csatorna: %s' % calculation['inst_channel']).append()

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        calculation = dict()
        calculation_representation_builder = self.create_additional_calculation_builder(calculation)
        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)
        return dict(**base_kwargs)

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [d['y'] for d in self.session.data['chart']]
        return dict(
            **kwargs,
            min=0,
            max=1,
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)
        return dict(**base_kwargs)

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel,
                               measure_run: MeasureRun, antenna: Antenna):
        header_map = super().generate_export_header(
            workstation=workstation,
            measure_run=measure_run,
            measure=measure,
            antenna=antenna
        )
        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [
            self._convert_timestamp(data['time']),
            str(data['result']),
            str(data.get('ant_channel', '')),
            str(data.get('inst_channel', ''))
        ]