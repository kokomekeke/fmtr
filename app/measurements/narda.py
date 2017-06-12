from app.measurements.base import *
import app
import eventlet
from math import ceil
from equipments.equipment_base import Equipment


@kernel.service_decorator('narda')
class MeasureNarda(Measure):
    name = 'narda'
    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'vbw_f', 'vbw_mode_f', 'avg_f',
                              'avg_stat', 'interval', 'period',
                             'avg_mode_f', 'avg_f', 'avg_time_f', 'ref_level_f', 'tracemode_f', 'det_f', 'no_val_f']

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.config['step'] = round((int(self.config['stop_f']) - int(self.config['start_f'])) / int(self.config['no_val_f']), 2)

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        row = row.strip("\r\n\t")
        data = row.split(',')

        start = int(self.config['start_f'])
        step = int(self.config['step'])

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        chart_data = []
        data_len = len(data)
        target_len = 400

        chunks_len = ceil(data_len/target_len)

        index = 0
        if data_len < target_len * 2:
            for v in data:
                chart_data.append(dict(
                    freq=(start + (step*index)),
                    value=value_compensation + float(v))
                )
                index += 1
        else:
            for chunk in self.chunks(data, chunks_len):
                chart_data.append(dict(
                    freq=(start + (step*index)),
                    value=value_compensation + max([float(i) for i in chunk]))
                )
                index += 1

        return chart_data

    def run(self):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')
        self.is_working = True

        result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=result_max,
            min=result_max-140
        ))

        equipment = self.get_equipment()  # type: Equipment
        equipment.enable_logging()

        try:
            for row in equipment.measure(self.equipment_params):
                self.save_result(row)
                chart_data = self.optimize_data_for_chart(row['result'])
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
        self.is_working = False
