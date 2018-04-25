from statistics import median

from app import render_without_request
from app.measurements.base import *
from app.models import Antenna
from sqlalchemy import desc
import datetime



@kernel.service_decorator('field_strength_hp')
class MeasureServiceFieldStrengthHP(MeasureService):
    print("hp fielnd strength measure class")
    name = 'field_strength_hp'
    measure_results = []

    equipment_param_keys = [
        'start_f',
        'stop_f',
        'rbw_f',
        'det_f',
        'interval',
        'period',
        'tracemode_f',
        'rbw_vbw_f',
        'ref_level_f',
        'inp_att_f'
    ]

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
        print("optimizng data for charts in occupancy hp")
        # row = row.strip("\r\n\t")
        # data = row.split(',')
        data = kwargs['time_domain_result']
        self.config['no_val_f'] = data_len = int(len(data))
        self.calculate_chunk_len(data_len)
        sweep_time=1000 #TODO obtain the sweep time

        sweep_start=time.time()


        print('field strength chart data:'+str(datetime.datetime.fromtimestamp(float(sweep_start))))

        chart_data = []

        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:


                chart_data.append(dict(
                    x=sweep_start+(index*(sweep_time/400)),
                    y=self.do_calculation(v, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                chart_data.append(dict(
                    x=sweep_start+(index*(sweep_time/400)),
                    y=self.do_calculation(max([float(i) for i in chunk]), self.equipment_params['k_factor'],
                                          self.SHIFT_NUMBER)
                ))
                index += 1

        return dict(chart=chart_data)

    def run(self):
        self.begin_time = datetime.datetime.now()

        print('now time:'+str(self.begin_time))
        return super().run()

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.warning('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        values = [float(d['y']) for d in kwargs['data']]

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

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        self.result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
        self.edges = dict(max=self.result_max, min=(self.result_max - 140))

        return dict(
            result_max=self.result_max,
            edges=self.edges,
            **base_kwargs
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        print('current chart data:'+str(kwargs['chart']))
        return dict(
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),
            begin_time=kwargs['start_time']
        )

    def map_live_data(self, **kwargs):
        return self.map_chart_data(**kwargs)

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)
        # Scan time conversion to second
        # Update sweep_time from last result and conversion to second
        header_map['sweep_time']['value'] = measure_run.results.order_by(desc(MeasureResult.created_at)).first().data['sweep_time']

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