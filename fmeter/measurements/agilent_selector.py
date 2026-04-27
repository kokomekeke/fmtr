from fmeter.measurements.base import *
from datetime import datetime

ADDRESS_MAP = {
    '111': '311', '112': '311', '113': '311', '114': '311',
    '121': '312', '122': '312', '123': '312', '124': '312',
    '211': '313', '212': '313', '213': '313', '214': '313',
    '221': '314', '222': '314', '223': '314', '224': '314'
}

class MeasureServiceAgilentSELECTOR(MeasureService):

    name = 'agilent_selector'

    equipment_param_keys = [
        'interval',
        'period',
        'ant_addr_first_f',
        # 'mid_addr_first_f',
        'inst_addr_first_f',
    ]

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {
            k: self.config[k] for k in self.equipment_param_keys
        }

        ant = self.equipment_params['ant_addr_first_f']
        self.equipment_params['mid_addr_first_f'] = ADDRESS_MAP.get(ant, '311')

        self.equipment_params['serial_addr_f'] = self.equipment_db.ip_addr

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        return dict(
            chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime(self.TIMESTAMP_FORMAT),
                y=str(kwargs['result'])
            )
        )

    def get_additional_calculation(self, **kwargs):

        calc = dict(
            ant=kwargs.get('ant_channel', ''),
            mid=kwargs.get('mid_channel', ''),
            rx=kwargs.get('inst_channel', ''),
        )

        builder = self.create_additional_calculation_builder(calc)

        return builder \
            .physical_value('ant').set_value(f"Antenna: {calc['ant']}").append() \
            .physical_value('mid').set_value(f"Köztes: {calc['mid']}").append() \
            .physical_value('rx').set_value(f"Vevő: {calc['rx']}").append() \
            .build()

    def generate_export_item(self, measure_result, k_factor):
        d = measure_result.data
        return [
            self._convert_timestamp(d['time']),
            str(d['result']),
            d.get('ant_channel', ''),
            d.get('mid_channel', ''),
            d.get('inst_channel', '')
        ]