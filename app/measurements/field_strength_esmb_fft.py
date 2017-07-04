from app.measurements.base import *
import app
import eventlet
from equipments.equipment_base import Equipment


@kernel.service_decorator('field_strength_esmb_fft')
class MeasureFieldStrengthESMBFFT(Measure):
    SHIFT_NUMBER = 120
    name = 'field_strength_esmb_fft'
    FREQ_FFT = 75000
    NO_VAL = 801

    equipment_param_keys = ['frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f', 'span_f', 'window_f', 'obw', 'start_f', 'stop_f', 'no_val_f']

    def config_equipment(self, config):
        self.config = config
        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        # self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        data = row
        data_len = len(data)
        self.calculate_chunk_len(data_len)

        start = float(self.config['start_f'])
        step = float(float(self.config['span_f']) / data_len)

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        # TODO hogyan számoljuk ki a frekvenciatartományt?

        chart_data = []
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                chart_data.append(dict(
                    x=(start + (step*index)),
                    y=round(value_compensation + float(v), 2)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                # print(start, step, index, self.config['data_chunks_len'])
                chart_data.append(dict(
                    x=(start + (step*index*self.config['data_chunks_len'])),
                    y=round(value_compensation + max([float(i) for i in chunk]), 2)
                ))
                index += 1

        return chart_data

    def run(self):
        # TODO hogyan számoljuk ki a várható min maxot
        result_max = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        edges = {'max': result_max, 'min': 0}

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=edges['max'],
            min=edges['min']
        ))

        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):
                chart_data = self.optimize_data_for_chart(row['result'])
                row['highest']['seek_level'] = round(row['highest']['seek_level'], 2)
                row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 2)
                chart_data = dict(seek_level=row['highest'], obw_data=row['obw_data'], data=chart_data,
                         labels=self.get_labels_for_chart(), max=edges['max'], min=edges['min'])
                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
