from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median
from equipments.equipment_base import Equipment
from app import render_without_request
import jsonpickle


@kernel.service_decorator('gps_request')
class MeasureServiceGPSRequest(MeasureService):
    print("gps measure")
    SHIFT_NUMBER = 0
    name = 'gps_request'
    measure_results = []
    amp_k_fact = 0

    equipment_param_keys = ['interval', 'period']

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in gps")
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port

        super().config_equipment(self.equipment_params)

    def optimize_data_for_width_chart(self, row):
        print("optimizing data for chart in gps")
        data = row['result_n'].strip("\r\n\t")
        # data=row

        print('gps data' + str(data))

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=float(data)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in gps")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def optimize_data_for_height_chart(self, row):
        print("optimizing data for chart in gps")
        data = row['result_e'].strip("\r\n\t")
        # data=row

        print('gps data' + str(data))

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=float(data)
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
        try:
            socket = app.kernel().socketio
            socket.emit('m_' + self.name + '_status', dict(
                status='start',
                labels=self.get_labels_for_chart(),
                config=render_without_request('measurements/' + self.name + '/config_form_static.html', shift_number = self.SHIFT_NUMBER,
                                              measure_config=self.get_label_value_map())
            ))

            self.measure_results_width = []
            self.measure_results_height = []

            equipment = self.get_equipment()  # type: Equipment

            for row in equipment.measure(self.equipment_params):


                print('.................................................')
                print(self.measure_results)

                self.measure_results_width.append(self.optimize_data_for_width_chart(row))
                self.measure_results_height.append(self.optimize_data_for_height_chart(row))
                print('gps res h' + str(self.measure_results_height))
                print('gps res w' + str(self.measure_results_width))

                min_value = min(self.measure_results_height, key=lambda point: point['x'])['x']
                max_value = max(self.measure_results_height, key=lambda point: point['x'])['x']

                chart_data = dict(
                    data=self.measure_results_width,
                    data_h=self.measure_results_height,
                    time_point=row['time'],
                    labels=self.measure_results,
                    max=min_value,
                    min=max_value,
                    results=row,

                )
                print('gps chart data' + str(chart_data))
                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
        finally:
            socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data

        return [datetime.datetime.fromtimestamp(data['time']).strftime('%H:%M:%S')] + [data['result_n'], data['result_e']]

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        return header_map