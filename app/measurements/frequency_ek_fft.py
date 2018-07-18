from app.label_map import LabelMap
from app.measurements.base import *
import app
import eventlet
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app.utils import hertz as format_hertz
from app import render_without_request
import json
from collections import OrderedDict


@kernel.service_decorator('frequency_ek_fft')
class MeasureServiceFrequencyEKFFT(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 6

    SHIFT_NUMBER = 120
    name = 'frequency_ek_fft'
    # frekvencia, ami ahhoz kell hogy az fft diagramját az adott if hez viszonyított frekvenciával shifteljük el
    FREQ_FFT = 12000
    NO_VAL = 801

    related_equipments = {
        'field_strength_ek': 'ek_id'
    }

    equipment_param_keys = [
        'frequency_f',
        'avg_no_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        # 'bw_f',
        'start_f',
        'stop_f',
        'no_val_f',
        'delay_time',
        'ek895_fft_mixer'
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
        'k_factor': 14,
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

    def __init__(self):
        super().__init__(frontend_enabled=False)

    @property
    def horizontal_title(self):
        return 'Idő'

    @property
    def vertical_title(self):
        return 'dBuV/m'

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

        ek_id = self.config['ek_id']
        self.ek_conf = self.get_config(ek_id)

        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.ek_conf['antenna']).k_factor
        self.equipment_params['ek895_fft_mixer'] = GlobalVar.get(key='ek895_fft_mixer').value
        self.equipment_params['ek895_fft_freq_error'] = GlobalVar.get(key='ek895_fft_freq_error').value

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result']
        data_len = len(data)
        self.calculate_chunk_len(data_len)

        obj = self.ek_conf

        norm_form = int((obj['frequency_f']))

        self.ek_freq = int(norm_form)

        start = float(self.ek_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / data_len)

        # start = float(self.config['start_f'])
        # step = float(float(self.config['span_f']) / data_len)

        chart_data = []
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                current_x = (start + (step * index))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x + self.equipment_params['ek895_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,  # here we need to add the ek895's receiver frequency
                    y=self.do_calculation(v, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                current_x = (start + (step * index * self.config['data_chunks_len']))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x + self.equipment_params['ek895_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.do_calculation(max([float(i) for i in chunk]), self.equipment_params['k_factor'],
                                          self.SHIFT_NUMBER)
                ))
                index += 1

        return dict(chart=chart_data)

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        self.esmb_measure = app.kernel().service('field_strength_esmb')
        self.result_max = self.SHIFT_NUMBER + \
                          float(self.equipment_params['k_factor']) + \
                          float(self.esmb_measure.amp_k_fact) + \
                          float(self.equipment_params['ek895_fft_mixer'])
        self.edges = dict(max=self.result_max, min=0)

        return dict(
            result_max=self.result_max,
            edges=self.edges,
            # TODO:???
            max=self.edges['max'],
            min=self.edges['min'],
            **base_kwargs
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)
        right_freq = round(kwargs['obw_data']['right_freq'], 6) - (self.config['frequency_f'] - float(self.ek_freq))
        left_freq = round(kwargs['obw_data']['left_freq'], 6) - (self.config['frequency_f'] - float(self.ek_freq))
        seek_freq = round(kwargs['highest']['seek_freq'], 6) - (self.config['frequency_f'] - float(self.ek_freq))

        # Frekvencia korrekció a kimért változóból
        frequency_corrected_left_freq = left_freq + self.equipment_params['ek895_fft_freq_error']
        frequency_corrected_right_freq = right_freq + self.equipment_params['ek895_fft_freq_error']
        frequency_corrected_seek_freq = seek_freq + self.equipment_params['ek895_fft_freq_error']

        values = [float(d['y']) for d in kwargs['chart']]
        min_value = min(values)
        max_value = max(values)

        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),
            max=max_value,
            min=min_value,
            delay_time=self.equipment_params['delay_time'],
            seek_level=round(kwargs['highest']['seek_level'], 6),
            seek_freq=frequency_corrected_seek_freq,

            right_freq=frequency_corrected_right_freq,
            left_freq=frequency_corrected_left_freq,

            band=round(kwargs['obw_data']['band'], 6),
        )

    def map_live_data(self, **kwargs):
        return self.map_chart_data(**kwargs)

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))

        calculation = dict(
            # freq_error=self.equipment_params['ek895_fft_freq_error'],
            seek_freq=kwargs['seek_freq'],
            seek_level=kwargs['seek_level'],
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('seek_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('seek_level').set_value_from_owner().set_unit(unit='dBuV').append() \
            # .physical_value('freq_error').set_value_from_owner(muliply=1.0).set_unit(unit='s').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    #
    #
    # def run(self):
    #     print("running in ek fft")
    #     # TODO hogyan számoljuk ki a várható min maxot
    #     result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
    #     edges = {'max': result_max, 'min': result_max - 170}
    #
    #     ek_measure = app.kernel().service('field_strength_ek')
    #
    #     socket = app.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         max=edges['max'],
    #         min=edges['min'],
    #         # config=render_without_request('measurements/' + self.name + '/config_form_together.html',fft_measure=self.measure, ek_measure=ek_measure.measure)
    #         # TODO this is controll the ek895?, why went wrong the controll
    #     ))
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params):
    #             chart_data = self.optimize_data_for_chart(row['result'])
    #             # print('data in ek_fft:'+str(chart_data))
    #             row['highest']['seek_level'] = round(row['highest']['seek_level'], 2)
    #             row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.ek_freq))
    #             row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.ek_freq))
    #             row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.ek_freq))
    #
    #             calculation = self.get_additional_calculation({
    #                 'results': chart_data,
    #                 'obw_data': row['obw_data'],
    #                 'seek_level': row['highest'],
    #                 'delay_time': self.equipment_params['delay_time'],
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
    #                 additional_calculation=readable_calculation
    #             )
    #
    #
    #             self.save_result(row, chart_data)
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun, antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure, antenna=antenna)

        # header_map['antenna']['value'] = antenna.name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.visualization_data
        return [
                   self._convert_timestamp(data['time']),
                   str(self._convert_data(data['seek_freq'])),
                   str(self._convert_data(data['seek_level']))
               ] + [d['y'] for d in data['chart']]

    def map_markers(self, index, marker):
        return [
            str(index), # Index
            str(self.strip_unit(marker['title']) * 1000),  # Frekvencia
            str(self.strip_unit(marker['label'])),  # Tererosseg
            str(marker['text']), # Comment
        ]