from app.measurements.base import *
import app
import eventlet
import datetime, time
from equipments.equipment_base import Equipment


@kernel.service_decorator('field_strength_ek')
class MeasureFieldStrengthEK(Measure):
    print("field strength measure class")
    SHIFT_NUMBER = 0
    name = 'field_strength_ek'
    measure_results = []

    equipment_param_keys = ["frequency_f", "meas_time_f", "bw_f", "dem_f", "interval", "period"]

    def config_equipment(self, config):
        print("configinq equipment in field strength ek")
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor

        print('after ek parameter')
        super().config_equipment(self.equipment_params)
        print('ek success config')

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in ek")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, 0, self.SHIFT_NUMBER)
            #y = self.do_calculation(data, self.config['antenna'].k_factor, self.SHIFT_NUMBER)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ek")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def run(self):
        print("running in ek")
        time.sleep(self.equipment_params['interval'])
        pass
