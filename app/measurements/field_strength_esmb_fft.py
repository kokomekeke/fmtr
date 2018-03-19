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
    print("esmb fft measure class")
    SHIFT_NUMBER = 120
    name = 'field_strength_esmb_fft'
    FREQ_FFT = 75000
    NO_VAL = 801
    esmb_measure = None
    print('begin the fft config in param')

    equipment_param_keys = [
        'frequency_f',
        'avg_time_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        'start_f',
        'stop_f',
        'no_val_f',
        'delay_time'
    ]

    related_equipments = {
        'field_strength_esmb': 'esmb_id'
    }

    time_key = 'avg_time_f'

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

        print("full esmb fft config:"+str(self.config))
        esmb_id = self.config['esmb_id']


        print('this is the esmb id:'+str(esmb_id))
        self.esmb_conf = self.get_config(esmb_id)
        print('esmb config params:' + str(self.esmb_conf))

        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.esmb_conf['antenna']).k_factor

        self.equipment_params['delay_time'] = self.config['delay_time']
        self.equipment_params['mixer_factor'] = self.config['mixer_factor'].k_factor
        # self.equipment_params['k_factor'] = 20.9
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        print('during the esmb_fft conf')
        super().config_equipment(self.equipment_params)
        print('finished the esmb_fft conf')

    def optimize_data_for_chart(self, row):
        print("optimizng data for charts in esmb fft: %s" % row)
        data = row
        print('data from fft:'+str(data))
        data_len = len(data)
        self.calculate_chunk_len(data_len)


        obj = self.esmb_conf
        print('act freq' + str(obj))

        norm_form = int((obj['frequency_f']))

        self.esmb_freq = int(norm_form)

        start = float(self.esmb_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / data_len)

        # TODO hogyan számoljuk ki a frekvenciatartományt?

        chart_data = []
        index = 0

        current_esmb_k_factor = db_session.query(Antenna).get(self.esmb_conf['antenna']).k_factor

        if data_len < self.data_target_len * 2:
            for v in data:


                current_esmb_amp_k_fact = self.esmb_measure.amp_k_fact
                current_mixer_k_factor = self.config['mixer_factor'].k_factor

                chart_data.append(dict(
                    x=(start + (step * index)),
                    y=self.do_calculation(
                        v,
                        current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor,
                        self.SHIFT_NUMBER)
                    # y=self.do_calculation(v, 20.9 + self.esmb_measure.amp_k_fact,self.SHIFT_NUMBER)

                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                # print(start, step, index, self.config['data_chunks_len'])

                chart_data.append(dict(
                    x=(start + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]),
                                          current_esmb_k_factor + self.esmb_measure.amp_k_fact +
                                          self.config[
                                              'mixer_factor'].k_factor, self.SHIFT_NUMBER)
                    # y=self.do_calculation(max([float(i) for i in chunk]),  20.9 + self.esmb_measure.amp_k_fact,self.SHIFT_NUMBER)

                ))
                index += 1

        return chart_data

    @staticmethod
    def get_additional_calculation(data):
        print("getting adttiinonal data for calculation in esmb fft")
        values = [d['y'] for d in data['results']]

        min_value = min(values)
        max_value = max(values)

        calculation = {
            'min': "%.2f dBuV/m" % min_value,
            'max': "%.2f dBuV/m" % max_value,
            'median': "%.2f dBuV/m" % median(values),
            'range': "%.2f dBuV/m" % (max_value - min_value),
            'obw_left': format_hertz(data['obw_data']['left_freq']),
            'obw_right': format_hertz(data['obw_data']['right_freq']),
            'obw': format_hertz(data['obw_data']['band']),
            'seek_freq': format_hertz(data['seek_level']['seek_freq']),
            'seek_level': "%.2f dBuV/m" % data['seek_level']['seek_level'],
            'amp_k_fact': data['amp_k_fact'],
            'delay_time': data['delay_time'],

        }

        print('calculated js elements:' + str(calculation))

        return calculation

    def run(self):
        print("esmb fft running in emasure class")
        # TODO hogyan számoljuk ki a várható min maxot
        self.esmb_measure = app.kernel().service('field_strength_esmb')
        result_max = self.SHIFT_NUMBER + float(db_session.query(Antenna).get(self.esmb_conf['antenna']).k_factor) + self.esmb_measure.amp_k_fact + \
                     self.config['mixer_factor'].k_factor
        # result_max = self.SHIFT_NUMBER + float(20.9 + self.esmb_measure.amp_k_fact)

        edges = {'max': result_max, 'min': 0}

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=edges['max'],
            min=edges['min'],
            # config=render_without_request('measurements/'+self.measure.equipment.slug+'/config_form_together.html', fft_measure=self.measure, esmb_measure=self.esmb_measure.measure)
            # TODO it is wrong
        ))

        equipment = self.get_equipment()  # type: Equipment
        print('field equipments:' + str(equipment))

        try:
            for row in equipment.measure(self.equipment_params, self.esmb_measure):
                chart_data = self.optimize_data_for_chart(row['result'])
                print('--------------- optimized chart data' + str(row))
                row['highest']['seek_level'] = round(row['highest']['seek_level'], 2)
                row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 2) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))
                row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 2) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))
                row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 2) - (
                        (self.config['frequency_f']) - float(self.esmb_freq))

                self.config['delay_time'] = (row['delay_time'])
                chart_data = dict(
                    seek_level=row['highest'],
                    obw_data=row['obw_data'],
                    data=chart_data,
                    labels=self.get_labels_for_chart(),
                    max=edges['max'],
                    min=edges['min'],
                    delay_time=row['delay_time'],
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations',
                                                                        self.get_additional_calculation({
                                                                            'results': chart_data,
                                                                            'obw_data': row['obw_data'],
                                                                            'seek_level': row['highest'],
                                                                            'amp_k_fact': self.esmb_measure.amp_k_fact,
                                                                            'delay_time': row['delay_time'],
                                                                        }))
                )
                datas = (chart_data['additional_calculation'])

                # print('before ordering:'+str(datas))

                calculation = (OrderedDict([
                    ('min', datas["min"]),
                    ('max', datas["max"]),
                    ('median', datas["median"]),
                    ('range', datas["range"]),
                    ('obw_left', datas["obw_left"]),
                    ("obw_right", datas["obw_right"]),
                    ("obw", datas["obw"]),
                    ("seek_freq", datas["seek_freq"]),
                    ("seek_level", datas["seek_level"]),
                    ("amp_k_fact", datas["amp_k_fact"]),
                    ("delay_time", datas["delay_time"])
                ]))

                # print('calc test:'+str(calculation))

                chart_data['additional_calculation'] = (calculation)

                # print('after ordering seek:' + str(chart_data['additional_calculation']))

                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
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
