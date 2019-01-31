from sqlalchemy import desc

from app.common import ArrayAlert
from app.label_map import TypeLabelMap
from app.measurements.base import *
from app.models import Antenna


@kernel.service_decorator('occupancy_hp')
class MeasureServiceOccupancyHP(MeasureService):
    name = 'occupancy_hp'
    print("occupancy hp measure")
    equipment_param_keys = [
        'start_f',
        'stop_f',
        'rbw_f',
        'det_f',
        'no_val_f',
        'interval',
        'period',
        'tracemode_f',
        'rbw_vbw_f',
        'ref_level_f',
        'inp_att_f'
    ]

    equipment_sch = [
        'start_time_sch',
        'sch_type'
    ]

    export_type = 'BANDSCAN'
    export_header_labelmap = 'hp_export'
    export_header_keys_blacklist = [
        'period',
        'auto_export',
        'avg_f',
        'avg_mode_f',
        'avg_stat',
        'avg_time_f',
        'interval',
        'ip_addr_f',
        'k_factor',
        'port_f',
        'ref_level_f',
        'tracemode_f',
        'vbw_f',
        'vbw_mode_f'
    ]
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

    alerts = [
        ArrayAlert(
            name='data',
            suffix='y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    @property
    def horizontal_title(self):
        return 'Frekvencia [Hz]'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV/m]'

    def apply_horizontal_axis(self, figurine):
        pass

    def apply_vertical_axis(self, figurine):
        pass

    @property
    def presentation(self):
        return [
            dict(
                id='chart',
                slug=self.name,
                result_name=self.client_result_name,
                handler_name=self.client_handler_name,
                data_key='chart',
                labels_key='labels',
                horizontal_title=self.horizontal_title,
                vertical_title=self.vertical_title,
                # horizontal_unit='s',
                # vertical_unit='s',
            )
        ]

    def config_equipment(self, config):
        print("configing eq in occupancy hp:" + str(config))
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.visa_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.config['step'] = round(
            (int(self.config['stop_f']) - int(self.config['start_f'])) / (int(self.config['no_val_f']) - 1), 2)
        '''
        #self.equipment_params['start_time_sch']=str(time.time())
        self.equipment_params['start_time_sch'] = str(self.get_schedule()) #TODO 2 nd case parameter not accepted
        self.equipment_params['sch_type'] = str(self.get_sch_type()) #TODO 2nd case parameter not accepted
        print('asserted:' + str(self.equipment_params['start_time_sch']))
        print('asserted type:' + str(self.equipment_params['sch_type']))

        print('hp params:'+str(self.equipment_params))
        '''
        try:
            self.min_limit = config['min_limit_f']
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        if int(self.config['no_val_f']) < self.data_target_len * 2:
            self.config['data_chunks_len'] = 1
        else:
            self.config['data_chunks_len'] = ceil(int(self.config['no_val_f']) / self.data_target_len)

        super().config_equipment(self.equipment_params)

    def give_schedule(self, sch):
        print("configing sch in hp")
        self.sch = sch
        self.equipment_sch['start_time_sch'] = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
        self.equipment_sch['sch_type'] = str(self.get_sch_type())  # TODO 2nd case parameter not accepted

        print('asserted:' + str(self.equipment_sch['start_time_sch']))
        print('asserted type:' + str(self.equipment_sch['sch_type']))

        print('hp eq sch:' + str(self.equipment_sch))

        super().give_schedule(self.equipment_sch)

    def optimize_data_for_chart(self, **kwargs):
        print("optimizng data for charts in occupancy hp")
        # row = row.strip("\r\n\t")
        # data = row.split(',')
        data = kwargs['result']
        self.config['no_val_f'] = data_len = int(len(data))
        self.calculate_chunk_len(data_len)

        start = int(self.config['start_f'])
        step = int(self.config['step'])

        print('occ chart data:' + str(data))

        chart_data = []

        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                #print('actual chart variable:' + str(v))

                chart_data.append(dict(
                    x=(start + (step * index)),
                    y=self.do_calculation(v, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                chart_data.append(dict(
                    x=(start + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]), self.equipment_params['k_factor'],
                                          self.SHIFT_NUMBER)
                ))
                index += 1

        return dict(chart=chart_data)

    def get_additional_calculation(self, **kwargs):

        calculation = dict(
            sweep_time=kwargs['sweep_time']
        )
        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('sweep_time').set_value_from_owner().set_unit(unit='s').append()

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        self.logger.warning("%s[%s] indicator calculation" % (self.name, self.measure.name))
        print('current ref level:'+str(kwargs['reference']))

        calculation = dict(
            attenuator=kwargs['attenuator'],
            reference=float(kwargs['reference'])+float(self.equipment_params['k_factor']),
            sweep_time=kwargs['sweep_time'],
        )
        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('attenuator').set_value_from_owner().append() \
            .physical_value('reference').set_value_from_owner().append() \
            .physical_value('sweep_time').set_value_from_owner().append() \
 \
            # self.logger.warning('Output %s' % calculation_representation_builder)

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
        super().map_chart_data(**kwargs)
        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in kwargs['chart']]
        return dict(
            **kwargs,
            min = min(values),
            max = max(values),
        )

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)
        # Scan time conversion to second
        # Update sweep_time from last result and conversion to second

        header_map['sweep_time'] = dict(
            label=TypeLabelMap('hp_export').get_label(key='sweep_time', default=''),
            value=measure_run.results.order_by(desc(MeasureResult.created_at)).first().data['sweep_time']
        )
        self._header_map_scale_divide(header_map, 'sweep_time', 1000, 3)

        # Resolve antenna entity
        header_map['antenna']['value'] = antenna.name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [datetime.fromtimestamp(data['time']).strftime('%H:%M:%S')] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]

    def map_markers(self, index, marker):
        return [
            str(index),  # Index
            str(self._convert_data(self.strip_unit(marker['title']) / 1000)),  # Frekvencia
            str(self._convert_data(self.strip_unit(marker['label']))),  # Tererosseg
            str(marker['text']),  # Comment
        ]
