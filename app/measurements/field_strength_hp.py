from app.measurements.base import *
import app
import eventlet
import datetime

from app.models import Antenna
from equipments.equipment_base import Equipment
from statistics import median
from app.label_map import LabelMap
from app.utils import hertz as format_hertz
from app import render_without_request


@kernel.service_decorator('field_strength_hp')
class MeasureServiceFieldStrengthHP(MeasureService):
    print("hp fielnd strength measure class")
    name = 'field_strength_hp'
    measure_results = []

    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'det_f', 'interval', 'period',
                            'tracemode_f', 'rbw_vbw_f', 'ref_level_f', 'inp_att_f']

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configing hp field strength measure")
        self.config = config
        self.config['start_f'] = self.config['stop_f'] = self.config['center_f']
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result'].strip("\r\n\t")

        return dict(
            chart=dict(
                x=datetime.datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
            )
        )

    def get_labels_for_chart(self):
        print("getting labels for charts in hp field strength ")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        app.kernel().app.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        app.kernel().app.logger.warning(
            'Input: %s' % json.dumps(self.dict_without_keys(kwargs, ['data', 'labels', 'chart', 'freqs', 'result']),
                                     indent=4, sort_keys=True))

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
            .physical_value('min').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBuV/m').append()

        app.kernel().app.logger.warning('Output %s' % calculation_representation_builder)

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
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        return self.map_chart_data(**kwargs)

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time']), self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result'])]
