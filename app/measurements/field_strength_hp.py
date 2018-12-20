from datetime import timedelta
from statistics import median

from app.common import HPArrayAlert
from app.label_map import TypeLabelMap
from app.measurements.base import *
from app.models import Antenna


@kernel.service_decorator('field_strength_hp')
class MeasureServiceFieldStrengthHP(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 2

    # Key of the context, which store the plotted data
    DATA_ATTRIBUTE_IN_RESULT = 'chart'

    # A vizualizalt adatok idobelyegenek formatuma
    TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M:%S.%f'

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

    export_type = 'FIELDSTRENGTH'
    export_header_labelmap = 'field_strength_hp_export'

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
        'start_f': 4,
        'stop_f': 5,
        'antenna': 6,
        'rbw_f': 7,
        'level_units': 8,
        'date': 9,
        'no_val_f': 10,
    }

    alerts = [
        HPArrayAlert(
            name='chart',
            suffix='y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    @property
    def horizontal_title(self):
        return 'Idő'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV/m]'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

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
                horizontal_unit='s',
                vertical_unit='s',
            )
        ]

    def config_equipment(self, config):

        self.config = config
        self.config['start_f'] = self.config['stop_f'] = self.config['center_f']
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.visa_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.equipment_params['no_val_f'] = self.config['no_val_f']

        self.min_limit = config['min_limit_f']
        self.max_limit = config['max_limit_f']

        super().config_equipment(self.equipment_params)

    def multiplyable_float(self, value):
        return value if value is not None else 1

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['time_domain_result']
        interval = float(self.config['interval'])
        period = float(self.config['period'])
        data_length = len(data)

        number_of_values = self.multiplyable_float(self.config['no_val_f'])

        start_time_epoch = float(kwargs['start_time'])
        start_time = datetime.fromtimestamp(float(kwargs['start_time']))
        formatted_start_time = start_time.strftime(self.TIMESTAMP_FORMAT)

        if data_length != number_of_values:
            self.logger.warning(
                'Frame[measure=%s, ts=%s] number of values from config is different the measured points size: config.no_val_f=%s, data.length=%s, ' % (
                    self.measure.name,
                    formatted_start_time,
                    number_of_values,
                    data_length
                ))

        self.data_target_len = data_length
        self.calculate_chunk_len(number_of_values)
        step = period / number_of_values
        self.config['step'] = step
        data_chunks_len = self.config['data_chunks_len']

        self.logger.warning(
            'Generate frame[measure=%s, ts=%s]: config.no_val_f=%s, condig.data_chunks_len=%s, config.step=%s ms, data.length=%s' % (
                self.measure.name,
                formatted_start_time,
                number_of_values,
                data_chunks_len,
                step,
                data_length
            )
        )

        chart_data = []
        index = 0

        '''
        if data_length < self.data_target_len * 2:
            for v in data:
                # Aktualis idobelyeg eloallitasa
                current_timestamp = start_time + timedelta(seconds=index * step)
                formatted_timestamp = current_timestamp.strftime(self.TIMESTAMP_FORMAT)
                # Aktualis meresi eredmeny
                value = self.do_calculation(
                    value=float(v),
                    k_factor=self.equipment_params['k_factor'],
                    shift_number=self.SHIFT_NUMBER
                )

                chart_data.append(dict(
                    x=formatted_timestamp,
                    y=value
                ))
                index += 1
        else:
        '''
        x_data = ''
        y_data = ''
        # TODO after each measure thr step number should be the same
        # TODO this number is fixed!! step=period/no_of_values
        for chunk in self.chunks(data, data_chunks_len):
            # Aktualis idobelyeg eloallitasa
            current_timestamp = start_time + timedelta(seconds=index * step)
            current_timestamp_epoch = start_time_epoch + (index * step)
            formatted_timestamp = current_timestamp.strftime(self.TIMESTAMP_FORMAT)
            # Aktualis meresi eredmeny
            value = self.do_calculation(
                value=max([float(i) for i in chunk]),
                k_factor=self.equipment_params['k_factor'],
                shift_number=self.SHIFT_NUMBER
            )
            # Plottolt pont {x,y}

            chart_data.append(dict(
                x=formatted_timestamp,
                y=value)
            )
            x_data = x_data + ',' + str(current_timestamp_epoch)
            y_data = y_data + ',' + str(value)

            index += 1

        # self.logger.warning('Generated graph data: timestamp=%s, no_point=%s, point[index=0]: %s' % ( formatted_start_time, len(chart_data), json.dumps(chart_data[0], indent=4, sort_keys=True)    ))

        return dict(
            chart=chart_data

        )

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        values = [float(d['y']) for d in kwargs['chart']]

        min_value = min(values)
        max_value = max(values)
        median_value = median(values)
        range_value = max_value - min_value

        calculation = dict(
            min=kwargs['min'],
            max=kwargs['max'],
            median=median_value,
            range=range_value,
            sweep_time=kwargs['sweep_time']
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('min').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('sweep_time').set_value_from_owner().set_unit(unit='sec').append()

        # self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        self.logger.warning("%s[%s] indicator calculation" % (self.name, self.measure.name))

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
        self.edges = dict(
            max=self.result_max,
            min=(self.result_max - 140)
        )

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
        self.logger.debug(
            'Visualize frame[measure=%s, ts=%s]: %s' % (
                self.measure.name,
                kwargs['time'],
                kwargs
            )
        )

        values = [float(d['y']) for d in kwargs['chart']]

        min_value = min(values)
        max_value = max(values)

        return dict(
            **kwargs,
            min=min_value,
            max=max_value,
            # chart=kwargs['chart'],
            labels=self.get_labels_for_chart(),
            begin_time=datetime.fromtimestamp(kwargs['start_time']).strftime(self.TIMESTAMP_FORMAT),
            finish_time=datetime.fromtimestamp(kwargs['end_time']).strftime(self.TIMESTAMP_FORMAT),
        )

    def map_live_data(self, **kwargs):
        return kwargs

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        mapper = TypeLabelMap('field_strength_hp')

        center_frequency = float(measure.configuration['center_f'])

        # Start frequency conversion to kHz
        header_map.update({'start_f': dict(
            label=mapper.get_label('start_f'),
            value=center_frequency
        )})
        # Stop frequency conversion to kHz
        header_map.update({'stop_f': dict(
            label=mapper.get_label('stop_f'),
            value=center_frequency
        )})
        # # Add data points
        # header_map.update({'no_val_f': dict(
        #     label=mapper.get_label('no_val_f'),
        #     value=401 # FIXME: nem beégetni, https://bitbucket.org/sgx/fmeter/issues/658/hp-t-rer-ss-g-m-r-s-adatpontok-sz-ma-hi
        # )})

        # Az rendezés helyreállítása
        header_map.move_to_end('antenna')
        header_map.move_to_end('rbw_f')
        header_map.move_to_end('level_units')
        header_map.move_to_end('date')
        header_map.move_to_end('no_val_f')

        self._header_map_scale_divide(header_map, 'start_f', 1000, 3)
        self._header_map_scale_divide(header_map, 'stop_f', 1000, 3)

        # Resolve antenna entity
        header_map['antenna']['value'] = antenna.name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data

        additional_calculations = measure_result.additional_calculation_map

        return [self._convert_timestamp(data['time'])] + [
            self.strip_unit(additional_calculations['median']),
            self.strip_unit(additional_calculations['min']),
            self.strip_unit(additional_calculations['max']),
            self.strip_unit(additional_calculations['range']),
        ] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['time_domain_result']]

    def map_markers(self, index, marker):
        return [
            str(index),
            str(marker['title']),  # Date
            str(self._convert_data(self.strip_unit(marker['label']))),  # Field strength
            str(marker['text']),  # Comment
        ]

    def generate_plot(self, measure_result: MeasureResult, ax):
        points = measure_result.visualization_data['chart']
        x_values = [self.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [self.get_representable_value(p['y'], measure_result.created_at) for p in points]
        ax.plot(x_values, y_values)
