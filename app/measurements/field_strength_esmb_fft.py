from app.measurements.base import *
import app
import eventlet
import datetime
from equipments.equipment_base import Equipment


@kernel.service_decorator('field_strength_esmb_fft')
class MeasureFieldStrengthESMBFFT(Measure):
    SHIFT_NUMBER = 0
    name = 'field_strength_esmb_fft'
    measure_results = []
    FREQ_FFT = 75000

    equipment_param_keys = ['frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f', 'span_f', 'window_f', 'obw']

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        if 1000 < self.data_target_len * 2:
            self.config['data_chunks_len'] = 1
        else:
            self.config['data_chunks_len'] = ceil(1000/self.data_target_len)

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        row = row.strip("\r\n\t")
        data = row.split(',')

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        chart_data = []
        start = 1
        step = 1
        data_len = 1000  # TODO hogyan számoljuk ki a frekvenciatartományt?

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
                chart_data.append(dict(
                    x=(start + (step*index*self.config['data_chunks_len'])),
                    y=round(value_compensation + max([float(i) for i in chunk]), 2)
                ))
                index += 1

        return chart_data

    def get_labels_for_chart(self):
        return [str(x) for x in range(1, 1000)]

    def run(self):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')
        self.is_working = True

        # TODO hogyan számoljuk ki a várható min maxot
        # result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            # max=result_max,
            # min=result_max-140
        ))

        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):
                self.save_result(row)
                chart_data = self.optimize_data_for_chart(row['result'])
                socket.emit('m_' + self.name, dict(data=chart_data, labels=self.get_labels_for_chart()))
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
        self.is_working = False
