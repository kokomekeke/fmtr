from app.measurements.base import *
import app
import eventlet
import datetime
from equipments.equipment_base import Equipment


@kernel.service_decorator('field_strength_ek')
class MeasureFieldStrengthEK(Measure):
    SHIFT_NUMBER = 0
    name = 'field_strength_ek'
    measure_results = []

    equipment_param_keys = ["frequency_f", "meas_time_f", "bw_f", "dem_f", "interval", "period"]

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        data = row['result'].strip("\r\n\t")

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=round(value_compensation + float(data), 2)
        )

    def get_labels_for_chart(self):
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def run(self):
        pass
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
        # socket = app.kernel().socketio
        # socket.emit('m_' + self.name + '_status', dict(
        #     status='start',
        #     labels=self.get_labels_for_chart()
        # ))
        #
        # self.measure_results = []
        #
        # equipment = self.get_equipment()  # type: Equipment
        # try:
        #     _start = datetime.datetime.now()
        #     for row in equipment.measure(self.equipment_params):
        #         # self.save_result(row)
        #         print('ek save result', datetime.datetime.now() - _start)
        #         self.measure_results.append(self.optimize_data_for_chart(row))
        #         print('ek append measure result', datetime.datetime.now() - _start)
        #         #socket.emit('m_' + self.name, dict(data=self.measure_results, labels=self.get_labels_for_chart()))
        #         print('ek socket emit', datetime.datetime.now() - _start)
        #         eventlet.sleep(0.001)
        #         _start = datetime.datetime.now()
        # except MeasureException as e:
        #     print(e.args[0])
        #     socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
        #
        # socket.emit('m_' + self.name + '_status', dict(status='stop'))
