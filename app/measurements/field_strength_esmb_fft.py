from app.measurements.base import *
import app
import eventlet
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app.utils import hertz as format_hertz
from app import render_without_request
import pprint
import time
import json
from collections import OrderedDict


@kernel.service_decorator('field_strength_esmb_fft')
class MeasureServiceFieldStrengthESMBFFT(MeasureService):
    SHIFT_NUMBER = 120
    name = 'field_strength_esmb_fft'
    # frekvencia, ami ahhoz kell hogy az fft diagramját az adott if hez viszonyított frekvenciával shifteljük elv
    FREQ_FFT = 75000
    NO_VAL = 801
    esmb_measure = None

    equipment_param_keys = [
        'frequency_f',
        'avg_time_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        # 'bw_f',
        'start_f',
        'stop_f',
        'no_val_f',
        'delay_time',
        'esmb_fft_mixer'
        # 'gpib_addr_f'
    ]

    related_equipments = {
        'field_strength_esmb': 'esmb_id'
    }

    time_key = 'avg_time_f'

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
        'avg_time_f': 11,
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
        'esmb_fft_mixer': 27,

        'gpib_addr_f': 28,
    }

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in esmb_fft" + str(config))
        self.config = config
        print("configin eq in esmb_fft" + str(self.config))
        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr

        print("full esmb fft config:" + str(self.config))
        esmb_id = self.config['esmb_id']

        print('this is the esmb id:' + str(esmb_id))
        self.esmb_conf = self.get_config(esmb_id)
        print('esmb config params:' + str(self.esmb_conf))

        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.esmb_conf['antenna']).k_factor

        self.equipment_params['delay_time'] = self.config['delay_time']
        self.equipment_params['esmb_fft_mixer'] = db_session.query(GlobalVar).get(self.config['esmb_fft_mixer']).value
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        # print('during the esmb_fft conf')
        super().config_equipment(self.equipment_params)
        # print('finished the esmb_fft conf')

    def optimize_data_for_chart(self, **kwargs):
        # print("optimizng data for charts in esmb fft: %s" % kwargs)
        data = kwargs['result']
        # print('data from fft:' + str(data))
        data_len = len(data)
        self.calculate_chunk_len(data_len)

        obj = self.esmb_conf
        # print('act freq' + str(obj))

        norm_form = int((obj['frequency_f']))

        self.esmb_freq = int(norm_form)

        start = float(self.esmb_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / data_len)

        # TODO hogyan számoljuk ki a frekvenciatartományt?

        chart_data = []
        index = 0

        current_esmb_k_factor = self.equipment_params['k_factor']

        if data_len < self.data_target_len * 2:
            for v in data:
                current_esmb_amp_k_fact = self.esmb_measure.amp_k_fact
                current_mixer_k_factor = self.equipment_params['esmb_fft_mixer']

                chart_data.append(dict(
                    x=(start + (step * index)),
                    y=self.do_calculation(
                        value=v,
                        k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor,
                        shift_number=self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                chart_data.append(dict(
                    x=(start + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(
                        value=max([float(i) for i in chunk]),
                        k_factor=current_esmb_k_factor + self.esmb_measure.amp_k_fact + self.equipment_params[
                            'esmb_fft_mixer'],
                        shift_number=self.SHIFT_NUMBER)
                ))
                index += 1

        return dict(chart=chart_data)

    def get_additional_calculation(self, **kwargs):
        app.kernel().app.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        app.kernel().app.logger.warning(
            'Input: %s' % json.dumps(self.dict_without_keys(kwargs, ['data', 'labels', 'chart', 'freqs', 'result']),
                                     indent=4, sort_keys=True))

        values = [d['y'] for d in kwargs['data']]

        min_value = min(values)
        max_value = max(values)

        calculation = dict(
            min=min_value,
            max=max_value,
            median=median(values),
            range=(max_value - min_value),
            obw_left=kwargs['obw_data']['left_freq'],
            obw_right=kwargs['obw_data']['right_freq'],
            obw=kwargs['obw_data']['band'],
            seek_freq=kwargs['seek_level']['seek_freq'],
            seek_level=kwargs['seek_level']['seek_level'],
            amp_k_fact=kwargs['amp_k_fact'],
            # amp_k_fact= self.esmb_measure.amp_k_fact,

            delay_time=kwargs['delay_time']
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('min').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('seek_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('seek_level').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('obw_left').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('obw_right').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('obw').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('amp_k_fact').set_value_from_owner().append() \
            .physical_value('delay_time').set_value_from_owner(muliply=1.0).set_unit(unit='s').append()

        app.kernel().app.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        self.esmb_measure = app.kernel().service('field_strength_esmb')
        self.result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor']) + float(
            self.esmb_measure.amp_k_fact) + self.equipment_params['esmb_fft_mixer']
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
        kwargs['highest']['seek_level'] = round(kwargs['highest']['seek_level'], 2)
        kwargs['highest']['seek_freq'] = round(kwargs['highest']['seek_freq'], 2) - (
                            (self.config['frequency_f']) - float(self.esmb_freq))
        kwargs['obw_data']['right_freq'] = round(kwargs['obw_data']['right_freq'], 2) - (
                            (self.config['frequency_f']) - float(self.esmb_freq))
        kwargs['obw_data']['left_freq'] = round(kwargs['obw_data']['left_freq'], 2) - (
                            (self.config['frequency_f']) - float(self.esmb_freq))

        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),
            max=self.edges['max'],
            min=self.edges['min'],
            seek_level=kwargs['highest'],
            # obw_data=kwargs['obw_data'],
            # delay_time=kwargs['delay_time'],
            # amp_k_fact=self.esmb_measure.amp_k_fact
        )

    def map_live_data(self, **kwargs):
        return self.map_chart_data(**kwargs)

    def run(self):
        equipment = self.get_equipment()  # type: Equipment
        return equipment.measure(self.equipment_params, self.esmb_measure)

    # def run(self):
    #     print("esmb fft running in emasure class")
    #     # TODO hogyan számoljuk ki a várható min maxot
    #     self.esmb_measure = app.kernel().service('field_strength_esmb')
    #     result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor']) + float(
    #         self.esmb_measure.amp_k_fact) + self.equipment_params['esmb_fft_mixer']
    #     # result_max = self.SHIFT_NUMBER + float(20.9 + self.esmb_measure.amp_k_fact)
    #
    #     edges = {'max': result_max, 'min': 0}
    #
    #     socket = app.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         max=edges['max'],
    #         min=edges['min'],
    #         # config=render_without_request('measurements/'+self.measure.equipment.slug+'/config_form_together.html', fft_measure=self.measure, esmb_measure=self.esmb_measure.measure)
    #         # TODO it is wrong
    #     ))
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #     print('field equipments:' + str(equipment))
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params, self.esmb_measure):
    #             chart_data = self.optimize_data_for_chart(row['result'])
    #             print('--------------- optimized chart data' + str(row))
    #             row['highest']['seek_level'] = round(row['highest']['seek_level'], 2)
    #             row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #             row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #             row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 2) - (
    #                     (self.config['frequency_f']) - float(self.esmb_freq))
    #
    #             self.config['delay_time'] = (row['delay_time'])
    #
    #             calculation = self.get_additional_calculation({
    #                 'results': chart_data,
    #                 'obw_data': row['obw_data'],
    #                 'seek_level': row['highest'],
    #                 'amp_k_fact': self.esmb_measure.amp_k_fact,
    #                 'delay_time': row['delay_time'],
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
    #                 delay_time=row['delay_time'],
    #                 additional_calculation=readable_calculation
    #             )
    #
    #             # chart_data['additional_calculation'] = (calculation)
    #
    #             # print('after ordering seek:' + str(chart_data['additional_calculation']))
    #
    #             self.save_result(row, chart_data)
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        # header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]
