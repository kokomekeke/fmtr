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
    rot_status=False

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
        'act_pos_f': 1,


    }

    equipment_param_keys = [
        'interval',
        'period',
        'set_pos_f'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in ant rot" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_rotator_f'] = self.equipment_db.port

        super().config_equipment(self.equipment_params)

        self.rot_status=True
        print('config rot succeded')
        time.sleep(2)
        self.rot_status=False

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in ant rot")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, 0, 0)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ant rot")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing addtiional calculations in ant rot")
        values = [d['y'] for d in data]

        return 0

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
                self.measure_results.append(self.optimize_data_for_chart(row))
                print('rotator datas:'+str(row))
                chart_data = dict(
                    data=self.measure_results,
                    labels=self.get_labels_for_chart(),

                )
                self.save_result(row, chart_data)
                print('data for' + str(row))
                print(str(chart_data))
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))


    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun, antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure, antenna=antenna)

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=0,
            value=data['result'])]
