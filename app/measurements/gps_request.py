from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('gps_request')
class MeasureGPSRequest(Measure):
    print("esmb measure")
    SHIFT_NUMBER = 0
    name = 'gps_request'
    measure_results = []
    amp_k_fact = 0

    equipment_param_keys = [ 'interval', 'period']

    def config_equipment(self, config):
        print("configin eq in gps")
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in gps")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in gps")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing addtiional calculations in gps")
        values = [d['y'] for d in data]

        min_value = min(values)
        max_value = max(values)

        calculation = {
            'min': "%.2f dBuV/m" % min_value,
            'max': "%.2f dBuV/m" % max_value,
            'median': "%.2f dBuV/m" % median(values),
            'range': "%.2f dBuV/m" % (max_value - min_value),
        }

        return calculation

    def run(self):
        print("gps running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html',
                                        measure_config=self.get_label_value_map())
        ))

        self.measure_results = []

        equipment = self.get_equipment()  # type: Equipment

        '''
        try:
            for row in equipment.measure(self.equipment_params):

                self.measure_results.append(self.optimize_data_for_chart(row))
                chart_data = dict(
                    data=self.measure_results,
                    labels=self.get_labels_for_chart(),
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation(self.measure_results))
                )
                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        '''
        row={'result': '6', 'time': 1515175788.8393712, 'amp_k_fact': 30}
        chart_data={'additional_calculation': {'min': {'label': 'Min', 'value': '77.00 dBuV/m'}, 'max': {'label': 'Max', 'value': '77.00 dBuV/m'}, 'range': {'label': 'Range', 'value': '0.00 dBuV/m'}, 'median': {'label': 'Median', 'value': '77.00 dBuV/m'}}, 'data': [{'x': '2018-01-05 18:09:48', 'y': 77.0}], 'labels': []}
        self.save_result(row, chart_data)
        socket.emit('m_' + self.name + '_status', dict(status='stop'))