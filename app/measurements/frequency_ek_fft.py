from app.common import Alert
from app.measurements.base import *
from app.models import Equipment as Equipment_db, Measure


@kernel.service_decorator('frequency_ek_fft')
class MeasureServiceFrequencyEKFFT(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 6
    ek_freq=0

    SHIFT_NUMBER = 120
    name = 'frequency_ek_fft'
    # frekvencia, ami ahhoz kell hogy az fft diagramját az adott if hez viszonyított frekvenciával shifteljük el
    FREQ_FFT = 12000
    NO_VAL = 800 #TODO it is coming with the length of the measure

    equipment_param_keys = [
        'frequency_f',
        'avg_no_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        'bw_f',
        'start_f',
        'stop_f',
        'no_val_f',
        'delay_time',
        'meas_time_f',
        'receiver_frequency_f',
        'dem_f'
    ]

    export_type = 'FFTSPECTRUM'
    export_header_order_map = {
        'export_type': 0,
        'date': 1,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'frequency_f': 4,
        'freq_fft_f': 5,
        'span_f': 6,
        'window_f': 7,
        'no_val_f': 8,
        'start_f': 9,
        'stop_f': 10,
        'avg_no_f': 11,
        'avg_mode_f': 12,
        'antenna': 13,
        'level_units': 15,
        'bw_f': 16,
        'interval': 17,
        'delay_time': 18,

        'det_f': 19,
        'period': 20,
        'dem_f': 21,
        'divider_f': 22,
        'meas_time_f': 23,
        # 'ip_addr_f': 24,
        # 'port_f': 25,
        'obw': 26,
        'ek895_fft_mixer': 27,

        'gpib_addr_f': 28,
    }

    time_key = 'avg_no_f'

    alerts = [
        Alert(
            name='highest.seek_level',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def resolve_minor_configurations(self, run: MeasureRun):
        """
        A seged meres konfiguraciojanak feloldasa
        :param run:
        :return:
        """
        if 'ek_id' in run.measure.configuration:
            run.measure.esmb_measure = db_session.query(Measure).get(run.measure.configuration['ek_id'])

    @property
    def additional_label(self):
        # TODO returns smtg extra
        print('aval ek freq')
        print('ek freq:'+str(self.config))
        print('eq freq:' + str(self.equipment_params))
        return self.ek_freq

    @property
    def horizontal_title(self):
        return 'Frekvencia [Hz]'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV]'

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

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):

        self.config = config

        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        # self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        self.additional_inst_id = 5  # Additional eq address
        additional_eq_db = db_session.query(Equipment_db).get(int(self.additional_inst_id))  #

        self.equipment_params['port_ek_f'] = db_session.query(Equipment_db).get(additional_eq_db.id).peeled_addr
        self.equipment_params['serial_args'] = additional_eq_db.port
        #print('act db:' + str(additional_eq_db))
        try:
            self.equipment_params['ch_selector_f'] = self.config['ch_selector_f']
        except:
            self.equipment_params['ch_selector_f'] ='A'

        self.equipment_params['ek895_fft_mixer'] = 0  # float(GlobalVar.get(key='ek895_fft_mixer').value)
        self.equipment_params['ek895_fft_freq_error'] = float(GlobalVar.get(key='ek895_fft_freq_error').value)

        try:
            self.min_limit = config['min_limit_f'] #todo adaptive handling
            self.max_limit = config['max_limit_f']
        except Exception:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result']
        data_len = len(data)
        self.calculate_chunk_len(data_len)

        # obj = self.ek_conf

        norm_form = int((self.config['receiver_frequency_f']))
        self.ek_freq = int(norm_form)

        start = float(self.ek_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / (data_len-1))
        self.obw_left_corr = round(kwargs['obw_data']['left_freq'], 6) - (
                    self.config['frequency_f'] - float(self.ek_freq)) - self.equipment_params['ek895_fft_freq_error']
        self.obw_right_corr = round(kwargs['obw_data']['right_freq'], 6) - (
                    self.config['frequency_f'] - float(self.ek_freq)) - self.equipment_params['ek895_fft_freq_error']
        # print('diagram left freq:'+str(self.obw_left_corr))

        # start = float(self.config['start_f'])
        # step = float(float(self.config['span_f']) / data_len)

        chart_data = []
        obw_data=[]
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                current_x = (start + (step * index))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x - self.equipment_params['ek895_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,  # here we need to add the ek895's receiver frequency
                    y=self.do_calculation(v, 0, self.SHIFT_NUMBER)
                ))
                if (float(frequency_corrected_current_x)>=self.obw_left_corr) and ((float(frequency_corrected_current_x))<=self.obw_right_corr):

                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.max_limit
                    ))
                else:
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.min_limit
                    ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                current_x = (start + (step * index * self.config['data_chunks_len']))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x - self.equipment_params['ek895_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.do_calculation(max([float(i) for i in chunk]), 0,         self.SHIFT_NUMBER)
                ))
                if (float(frequency_corrected_current_x)>=self.obw_left_corr) and ((float(frequency_corrected_current_x))<=self.obw_right_corr):
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.max_limit
                        #TODO select by max value +20
                    ))
                else:
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.min_limit
                        #TODO select by min -20
                    ))
                index += 1

        #print('curr step:' + str(step) + 'end index:' + str(index) + 'curr chart data:' + str(chart_data))

        return dict(chart=chart_data, chart_obw=obw_data)

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        self.esmb_measure = app.kernel().service('field_strength_esmb')
        self.result_max = self.SHIFT_NUMBER + 0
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
        right_freq = round((kwargs['obw_data']['right_freq']) - (self.config['frequency_f'] - float(self.ek_freq)),3)
        left_freq = round((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.ek_freq)),3)
        seek_freq = round((kwargs['highest']['seek_freq']) - (self.config['frequency_f'] - float(self.ek_freq)),3)

        # Frekvencia korrekció a kimért változóból
        frequency_corrected_left_freq = left_freq -self.equipment_params['ek895_fft_freq_error']
        frequency_corrected_right_freq = right_freq - self.equipment_params['ek895_fft_freq_error']
        frequency_corrected_seek_freq = seek_freq - self.equipment_params['ek895_fft_freq_error']

        values = [float(d['y']) for d in kwargs['chart']]

        #print('curr freq error:'+str(self.equipment_params['ek895_fft_freq_error']))
        #print('curr obw to chart:'+str(kwargs['chart_obw']))

        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),
            delay_time=self.equipment_params['delay_time'],
            seek_level=round(kwargs['highest']['seek_level'], 2),
            seek_freq=frequency_corrected_seek_freq,
            obw=frequency_corrected_right_freq - frequency_corrected_left_freq,
            right_freq=frequency_corrected_right_freq,
            left_freq=frequency_corrected_left_freq,
            obw_curve=kwargs['chart_obw'],

            band=round(kwargs['obw_data']['band'], 3),
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in kwargs['chart']]
        self.logger.debug('current values:' + str(values))
        return dict(
            **kwargs,
            min=min(values),
            max=max(values),
        )

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        self.logger.warning(
            "%s[%s] additional calculation seek freq corrected" % (self.name, self.measure.name) + str(kwargs['seek_freq']))

        #print('ek freq correction:'+str(self.equipment_params['ek895_fft_freq_error']))
        calculation = dict(
            # freq_error=self.equipment_params['ek895_fft_freq_error'],
            left_freq=round((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.ek_freq)) -
                      self.equipment_params['ek895_fft_freq_error'],3),
            right_freq=round((kwargs['obw_data']['right_freq']) - (
            self.config['frequency_f'] - float(self.ek_freq)) - self.equipment_params['ek895_fft_freq_error'],3),
            obw=(round((kwargs['obw_data']['right_freq']) - (self.config['frequency_f'] - float(self.ek_freq)) - self.equipment_params['ek895_fft_freq_error'])-((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.ek_freq)) -self.equipment_params['ek895_fft_freq_error']),3),
            seek_freq=round(kwargs['seek_freq'], 3),
            seek_level=round(kwargs['seek_level'],2),
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('seek_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('seek_level').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('left_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('right_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('obw').set_value_from_owner().set_unit(unit='Hz').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        #print('ek fft header map:' + str(header_map))
        # header_map['antenna']['value'] = antenna.name
        header_map['frequency_f']['value'] = str(header_map['frequency_f']['value']) + " Hz"
        header_map['span_f']['value'] = str(header_map['span_f']['value']) + " Hz"
        header_map['bw_f']['value'] = str(header_map['bw_f']['value']) + " Hz"
        header_map['meas_time_f']['value'] = str(header_map['meas_time_f']['value']) + " ms"
        header_map['obw']['value'] = str(header_map['obw']['value']) + " %"
        header_map['interval']['value'] = str(header_map['interval']['value']) + " s"
        header_map['delay_time']['value'] = str(header_map['delay_time']['value']) + " s"

        header_map['level_units']['value'] = "dBuV"

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.visualization_data
        #print('CURR vis data:' + str(data['obw']))
        #print('CURR vis data:' + str(data['right_freq']))

        return [
                   self._convert_timestamp(data['time']),
                   self._convert_data_safe(data, 'seek_freq'),
                   self._convert_data_safe(data, 'seek_level'),
                   self._convert_data_safe(data, 'right_freq'),
                   self._convert_data_safe(data, 'left_freq'),
                   self._convert_data_safe(data, 'obw'),
               ] + [d['y'] for d in data['chart']]

    def map_markers(self, index, marker):
        return [
            str(index),  # Index
            str(self._convert_data(self.strip_unit(marker['title']) / 1000)),  # Frekvencia
            str(self._convert_data(self.strip_unit(marker['label']))),  # Tererosseg
            str(marker['text']),  # Comment
        ]

    def generate_plot(self, measure_result: MeasureResult, ax):
        points = measure_result.visualization_data['chart']

        x_values = [self.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [self.get_representable_value(p['y'], measure_result.created_at) for p in points]

        ax.plot(x_values, y_values)
