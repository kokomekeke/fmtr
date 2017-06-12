from app.measurements.base import *
import app
import eventlet
import datetime
from equipments.equipment_base import Equipment

@kernel.service_decorator('field_strength_hp')
class MeasureFieldStrengthHP(Measure):
    name = 'field_strength_hp'
    measure_results = []

    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'det_f', 'interval', 'period',
                            'tracemode_f', 'rbw_vbw_f', 'sweeptime_f', 'ref_level_f', 'inp_att_f']

    def config_equipment(self, config):
        self.config = config
        self.config['start_f'] = self.config['stop_f'] = self.config['center_f']
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.config['step'] = round((int(self.config['stop_f']) - int(self.config['start_f'])) / 1, 2)

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        data = row['result'].strip("\r\n\t")

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        return dict(
            datetime=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            value=round(value_compensation + float(data), 2)
        )

    def run(self):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')
        self.is_working = True

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(status='start'))

        self.measure_results = []

        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):
                self.save_result(row)
                self.measure_results.append(self.optimize_data_for_chart(row))
                socket.emit('m_' + self.name, self.measure_results)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
        self.is_working = False
