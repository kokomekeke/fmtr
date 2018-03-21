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


@kernel.service_decorator('esmb_fft_frequency_corr')
class MeasureServiceESMBFFTfrequencycorrection(MeasureService):
    print("frequency corr measure")
    SHIFT_NUMBER = 120
    name = 'esmb_fft_frequency_corr'
    FREQ_FFT = 12000
    NO_VAL = 801

    equipment_param_keys = [
        'frequency_f',
        'avg_time_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        'start_f',
        'stop_f',
        'no_val_f'
    ]

    related_equipments = {
        'field_strength_esmb': 'esmb_id'
    }

    time_key = 'avg_time_f'

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configing eq in esmb fft freq corr")
        self.config = config
        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.equipment_params['mixer_factor'] = db_session.query(GlobalVar).get(self.config['mixer_factor']).k_factor
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        print("optimizng data for charts fft freq corr")
        data = row
        data_len = len(data)
        self.calculate_chunk_len(data_len)
        esmb_id = ((self.config['esmb_id']))
        # TODO emsb frekijét ki kell venni a db-ből
        self.esmb_conf = (self.get_esmb_config(esmb_id))

        obj = json.JSONDecoder().decode(self.esmb_conf)
        print('act freq' + str(obj))

        norm_form = int((obj['frequency_f']))

        self.esmb_freq = int(norm_form)

        start = float(self.esmb_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / data_len)

        chart_data = []
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                chart_data.append(dict(
                    x=(start + (step * index)),
                    y=self.do_calculation(v,
                                          self.equipment_params['k_factor'] + self.esmb_measure.amp_k_fact +
                                          self.config[
                                              'mixer_factor'].k_factor, self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                # print(start, step, index, self.config['data_chunks_len'])
                chart_data.append(dict(
                    x=(start + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]),
                                          self.equipment_params['k_factor'] + self.esmb_measure.amp_k_fact +
                                          self.config[
                                              'mixer_factor'].k_factor, self.SHIFT_NUMBER)
                ))
                index += 1

        return chart_data

    @staticmethod
    def get_additional_calculation(data):
        print("doing additional calc in esmb fft")
        values = [d['y'] for d in data['results']]

        min_value = min(values)
        max_value = max(values)

        calculation = {
            # 'frequency_error': "%.2f Hz" % data['error_freq']['error_freq'],
            'obw': format_hertz(data['obw_data']['band']),
            'seek_freq': format_hertz(data['seek_level']['seek_freq']),
            'seek_level': "%.6f dBuV/m" % data['seek_level']['seek_level'],
            'freq_error': "%.6f Hz" % data['freq_error']['freq_error'],

        }

        return calculation

    def run(self):
        print("running in esmb fft")
        # TODO hogyan számoljuk ki a várható min maxot
        self.esmb_measure = app.kernel().service('field_strength_esmb')
        result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor']) + self.esmb_measure.amp_k_fact + \
                     self.config['mixer_factor'].k_factor
        edges = {'max': result_max, 'min': result_max - 170}

        esmb_measure = app.kernel().service('field_strength_esmb')
        self.esmb_measure = app.kernel().service('field_strength_esmb')

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=edges['max'],
            min=edges['min'],
            # config=render_without_request('measurements/' + self.name + '/config_form_together.html', fft_measure=self.measure, esmb_measure=esmb_measure.measure)
            # TODO this cause problem
        ))

        equipment = self.get_equipment()  # type: Equipment
        print('corr equipments:' + str(equipment))

        try:
            for row in equipment.measure(self.equipment_params, self.esmb_measure):
                print('esmb fft corr back error' + str(row['freq_error']))

                chart_data = self.optimize_data_for_chart(row['result'])

                row['highest']['seek_level'] = round(row['highest']['seek_level'], 6)
                row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 6) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))
                row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 6) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))
                row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 6) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))
                chart_data = dict(
                    seek_level=row['highest'],
                    obw_data=row['obw_data'],
                    data=chart_data,
                    labels=self.get_labels_for_chart(),
                    max=edges['max'],
                    min=edges['min'],
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations',
                                                                        self.get_additional_calculation({
                                                                            'results': chart_data,
                                                                            'obw_data': row['obw_data'],
                                                                            'seek_level': row['highest'],
                                                                            'freq_error': row['freq_error']
                                                                        }))
                )
                frequency_error_forward = (row['freq_error'])
                print('ez a freki error' + str(frequency_error_forward))

                datas = (chart_data['additional_calculation'])

                print('before ordering:' + str(datas))

                calculation = (OrderedDict([("obw", datas["obw"]),
                                            ("seek_freq", datas["seek_freq"]), ("seek_level", datas["seek_level"]),
                                            ("freq_error", datas["freq_error"])]))

                print('calc test:' + str(calculation))

                chart_data['additional_calculation'] = (calculation)

                self.save_result(row, chart_data)

                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
                self.save_globals(frequency_error_forward)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]
