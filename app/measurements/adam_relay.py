import datetime
from statistics import median

from sqlalchemy import desc

from app.measurements.base import *
from app.models import Antenna


@kernel.service_decorator('adam_relay')
class MeasureServiceAdamRELAY(MeasureService):
    SHIFT_NUMBER = 0
    name = 'adam_relay'
    amp_k_fact = 0

    equipment_param_keys = [
        'interval',
        'period',
        'ant_addr_f'
    ]

    def __init__(self, equipment_entity=None):
        super().__init__(frontend_enabled=False, equipment_entity=equipment_entity)


    @property
    def horizontal_title(self):
        return 'Idő'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    @property
    def vertical_title(self):
        return ''

    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_adam_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_adam_f'] = self.equipment_db.port
        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result'].strip("\r\n\t")

        return dict(chart=dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime(self.TIMESTAMP_FORMAT),
            y=self.do_calculation(data, 0, 0)
        ))

    def get_labels_for_chart(self):
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):

        values = [d['y'] for d in kwargs['data']]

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
            .physical_value('min').set_value_from_owner().append() \
            .physical_value('max').set_value_from_owner().append() \
            .physical_value('median').set_value_from_owner().append() \
            .physical_value('range').set_value_from_owner().append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        calculation = dict()

        calculation_representation_builder = self.create_additional_calculation_builder(calculation)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in self.session.data['chart']]
        return dict(
            **kwargs,
            # chart=self.session.data['chart'],
            min = min(values),
            max = max(values),
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)
        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)

        # Update sweep_time from last result and conversion to second
        header_map['sweep_time']['value'] = measure_run.results.order_by(desc(MeasureResult.created_at)).first().data[
            'sweep_time']
        self._header_map_scale_divide(header_map, 'sweep_time', 1000, 3)

        # Resolve antenna entity
        header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name
        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]
