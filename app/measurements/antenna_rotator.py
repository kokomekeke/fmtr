from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('antenna_rotator')
class MeasureServiceAntennaROTATOR(MeasureService):
    print("antenna measure")
    SHIFT_NUMBER = 0
    name = 'antenna_rotator'
    measure_results = []
    amp_k_fact = 0

    # Filetype field of the export header
    export_type = 'FIELD_STRENGTH'
    # Input parameter list which NOT populated in export header
    export_header_keys_blacklist = [
        'interval',
        'bw_f'
    ]
    export_header_labelmap = 'antenna_rotator_export'
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'antenna': 4,
        'frequency_f': 5,
        'det_f': 6,
        # 'interval': 7,
        'period': 8,
        'dem_f': 9,
        # 'bw_f': 10,
        'divider_f': 11,
        'meas_time_f': 12,

    }

    equipment_param_keys = [
        'det_f',
        'interval',
        'period',
        'frequency_f',
        'dem_f',
        'bw_f',
        'divider_f',
        'meas_time_f'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in ant rot" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in ant rot")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ant rot")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing addtiional calculations in ant rot")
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
        print("ant rot running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html', shift_number = self.SHIFT_NUMBER,
                                          measure_config=self.get_label_value_map())
        ))

        self.measure_results = []

        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):
                self.amp_k_fact = row['amp_k_fact']
                self.measure_results.append(self.optimize_data_for_chart(row))
                chart_data = dict(
                    data=self.measure_results,
                    labels=self.get_labels_for_chart(),
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations',
                                                                        self.get_additional_calculation(
                                                                            self.measure_results))
                )
                self.save_result(row, chart_data)
                print('data for' + str(row))
                print(str(chart_data))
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
            value=data['result'])]
