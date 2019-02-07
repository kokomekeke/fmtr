from app.common import Alert
from app.measurements.base import *
from app.models import Antenna
from app.models import Equipment as Equipment_db
from equipments.equipment_base import Equipment


@kernel.service_decorator('esmb_fft_frequency_corr')
class MeasureServiceESMBFFTfrequencycorrection(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 6

    SHIFT_NUMBER = 120
    name = 'esmb_fft_frequency_corr'
    FREQ_FFT = 12000
    NO_VAL = 800

    ESMB_CORRECTION_EPSILON = 1.0  # Hibahatar ami alatt megtartjuk az elozo kalibrácios erteket

    equipment_param_keys = [
        'frequency_f',
        'avg_no_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        'start_f',
        'stop_f',
        'no_val_f'
    ]

    time_key = 'avg_no_f'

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
        'k_factor': 14,
        'level_units': 15,
        'bw_f': 16,
        'interval': 17,
        # 'delay_time': 18,

        'det_f': 19,
        'period': 20,
        'dem_f': 21,
        'divider_f': 22,
        'meas_time_f': 23,
        # 'ip_addr_f': 24,
        # 'port_f': 25,
        'obw': 26,
        'esmb_fft_mixer': 27,

        'gpib_addr_f': 28,
    }

    alerts = [
        Alert(
            name='highest.seek_level',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self, equipment_entity=None):
        super().__init__(frontend_enabled=False, equipment_entity=equipment_entity)

    @property
    def horizontal_title(self):
        return 'Frekvencia [Hz]'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV/m]'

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
        pass

    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):
        #print("configing eq in esmb fft freq corr")
        self.config = config
        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.visa_addr

        self.additional_inst_id = 4  # Additional eq address
        additional_eq_db = db_session.query(Equipment_db).get(int(self.additional_inst_id))  #

        self.equipment_params['ip_addr_f'] = additional_eq_db.visa_addr
        try:
            self.equipment_params['ch_selector_f'] = 'A'#self.config['ch_selector_f']
        except:
            self.equipment_params['ch_selector_f'] ='A'

        self.equipment_params['esmb_fft_mixer'] = GlobalVar.get(key='esmb_fft_mixer').value
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        self.logger.info("full esmb fft config:" + str(self.config))
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor

        try:
            self.min_limit = config['min_limit_f'] #todo adaptive handling
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        super().config_equipment(self.equipment_params)

    def process(self, **kwargs):

        # Adding current tick data to the session
        frequency_error_forward = kwargs['freq_error']['freq_error']
        kwargs.pop('freq_error')

        # Adatok mentése a sessionbe.
        self.session.tick(freq_error=frequency_error_forward, **kwargs)

    def optimize_data_for_chart(self, **kwargs):
        #print("optimizng data for charts fft freq corr")
        data = kwargs['result']
        data_len = len(data)
        self.calculate_chunk_len(data_len)

        norm_form = int((self.config['receiver_frequency_f']))
        self.esmb_freq = int(norm_form)

        self.amp_k_fact = kwargs['amp_k_fact']
        start = float(self.esmb_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / (data_len-1))

        self.amp_k_fact = kwargs['amp_k_fact']
        self.current_mixer_k_factor = self.equipment_params['esmb_fft_mixer']
        self.antenna_factor = self.equipment_params['k_factor']

        chart_data = []
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                k_factor = self.antenna_factor + self.amp_k_fact + self.current_mixer_k_factor
                #print('current_k_factor1:' + str(k_factor))

                current_x = (start + (step * index))
                # Frekvencia korrekció a kimért változóból

                chart_data.append(dict(
                    x=current_x,
                    y=self.do_calculation(
                        value=v,
                        k_factor=k_factor,  # TODO get the k_fact and amp_k_fact
                        # k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor,
                        shift_number=self.SHIFT_NUMBER)
                ))
                index += 1

        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                current_esmb_amp_k_fact = self.amp_k_fact
                current_mixer_k_factor = self.equipment_params['esmb_fft_mixer']

                k_factor = self.antenna_factor + self.amp_k_fact + self.equipment_params[
                    'esmb_fft_mixer']
                # k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor
                #print('current_k_factor2:' + str(k_factor))

                current_x = (start + (step * index * self.config['data_chunks_len']))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x + self.equipment_params['esmb_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.do_calculation(
                        value=max([float(i) for i in chunk]),
                        k_factor=self.antenna_factor + self.amp_k_fact + self.equipment_params['esmb_fft_mixer'],
                        # k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor,
                        shift_number=self.SHIFT_NUMBER)
                ))
                index += 1

        #print('curr step esmb-fft corr:' + str(step) + 'end index:' + str(index) + 'curr chart data:' + str(chart_data))

        return dict(chart=chart_data)

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)
        #print('Act results:' + str(kwargs))

        self.result_max = self.SHIFT_NUMBER + \
                          float(self.equipment_params['k_factor']) + \
                          self.equipment_params['esmb_fft_mixer']
        self.edges = dict(max=self.result_max, min=self.result_max - 170)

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
        #print('data to chart:' + str(kwargs))
        values = [float(d['y']) for d in kwargs['chart']]

        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),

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
        # self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        #print('calc data:' + str(kwargs))
        calculation = dict(
            # obw=kwargs['obw_data']['band'],
            # obw_left=kwargs['obw_data']['left_freq'],
            # obw_right=kwargs['obw_data']['right_freq'],
            seek_freq=kwargs['highest']['seek_freq'],
            seek_level=kwargs['highest']['seek_level'],
            freq_error=self.session.average('freq_error'),

        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('seek_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('seek_level').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('freq_error').set_value_from_owner().set_unit(unit='Hz').append()
        # .physical_value('obw_left').set_value_from_owner().set_unit(unit='Hz').append() \
        # .physical_value('obw_right').set_value_from_owner().set_unit(unit='Hz').append() \
        # .physical_value('obw').set_value_from_owner().set_unit(unit='Hz').append() \

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def run(self):
        self.esmb_measure = None
        equipment = self.get_equipment()  # type: Equipment
        return equipment.measure(self.equipment_params, self.esmb_measure)

    # def run(self):
    #     #print("running in esmb fft")
    #     # TODO hogyan számoljuk ki a várható min maxot
    #     self.esmb_measure = app.kernel().service('field_strength_esmb')
    #     result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor']) + self.esmb_measure.amp_k_fact + \
    #                  self.equipment_params['esmb_fft_mixer']
    #     edges = {'max': result_max, 'min': result_max - 170}
    #
    #     esmb_measure = app.kernel().service('field_strength_esmb')
    #     self.esmb_measure = app.kernel().service('field_strength_esmb')
    #
    #     socket = app.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         max=edges['max'],
    #         min=edges['min'],
    #         # config=render_without_request('measurements/' + self.name + '/config_form_together.html', fft_measure=self.measure, esmb_measure=esmb_measure.measure)
    #         # TODO this cause problem
    #     ))
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #     print('corr equipments:' + str(equipment))
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params, self.esmb_measure):
    #             print('esmb fft corr back error' + str(row['freq_error']))
    #
    #             chart_data = self.optimize_data_for_chart(row['result'])
    #
    #             row['highest']['seek_level'] = round(row['highest']['seek_level'], 6)
    #             row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 6) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #             row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 6) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #             row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 6) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #
    #             calculation = self.get_additional_calculation({
    #                 'results': chart_data,
    #                 'obw_data': row['obw_data'],
    #                 'seek_level': row['highest'],
    #                 'freq_error': row['freq_error']
    #             })
    #
    #             readable_calculation = LabelMap.get_label_value_map('additional_calculations', calculation)
    #
    #             chart_data = dict(
    #                 seek_level=row['highest'],
    #                 obw_data=row['obw_data'],
    #                 data=chart_data,
    #                 labels=self.get_labels_for_chart(),
    #                 max=edges['max'],
    #                 min=edges['min'],
    #                 additional_calculation=readable_calculation,
    #             )
    #             # Adding current tick data to the session
    #             frequency_error_forward = (row['freq_error']['freq_error'])
    #
    #             # app.kernel().app.logger.warning('Current "%s" session: %s' % (self.name, self.session))
    #             self.session.tick(freq_error=frequency_error_forward)
    #
    #             self.save_result(row, chart_data)
    #
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #
    #
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        #print('esmb fft corr header map:' + str(header_map))
        # header_map['antenna']['value'] = antenna.name
        header_map['frequency_f']['value'] = str(header_map['frequency_f']['value']) + " Hz"
        header_map['span_f']['value'] = str(header_map['span_f']['value']) + " Hz"
        header_map['bw_f']['value'] = str(header_map['bw_f']['value']) + " Hz"
        header_map['meas_time_f']['value'] = str(header_map['meas_time_f']['value']) + " ms"
        header_map['obw']['value'] = str(header_map['obw']['value']) + " %"
        header_map['interval']['value'] = str(header_map['interval']['value']) + " s"

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.visualization_data
        return [
                   self._convert_timestamp(data['time']),
                   str(self._convert_data(data['freq_error']['freq_error']))
               ] + [
                   self._calculate_actual_value(
                       measure_result=measure_result,
                       k_factor=k_factor,
                       value=d) for d in data['result']]

    def pre_process(self, measure_session: MeasurementSession):
        initial_freq_error = 0.0
        self.initialize_variables(esmb_freq_error=initial_freq_error)
        measure_session.declare(freq_error=None)

    def post_process(self, measure_session: MeasurementSession):
        """
        Writing global variable 'freq_error' for frequency error
        :param measure_session: Currently executed MeasureRun
        :return:
        """

        avg_freq_error = measure_session.average(key='freq_error')
        if self.ESMB_CORRECTION_EPSILON >= avg_freq_error:
            self.save_globals(esmb_fft_freq_error=avg_freq_error)
        return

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