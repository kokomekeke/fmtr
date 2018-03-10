from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app import render_without_request




@kernel.service_decorator('sat_tandberg')
class MeasureServiceSATTandberg(MeasureService):
    print("sat measure")
    SHIFT_NUMBER = 0
    name = 'sat_tandberg'
    measure_results = []


    equipment_param_keys = [

        'interval',
        'period',
        "symbol_rate_f",
        "fec_rate_f",
        "freq_set_f",
        "lnb_freq_f",
        "freq_search_range_f",
        "pol_select_f",
        "lnb_switch_f",
        "lnb_22khz_f",
        "lnb_boost_f",
        "spectr_sense_f",
        "inp_roll_off_f",
        "inp_mod_type_f",
        "outp_mode_f",
        "range_mode_f"

    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin tandberg"+str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in sat")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, 0, 0)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in sat")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing addtiional calculations in sat"+str(data))

        value=data.split(',')
        print('act tandberg data:'+str(value[1]))




        calculation = {
            'Aktuális bemenet': "%.2f " % float(value[1]),
            'Status': "%.2f " % float(value[2]),
            'Jelszint': "%.2f " % float(value[3]),
            'BER': "%.2f " % float(value[4]),
            'CIN': "%.2f " % float(value[5]),
            'CIN margin': "%.2f " % float(value[6]),
        }

        return calculation

    def run(self):
        print("sat running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html',measure_config=self.get_label_value_map())
        ))

        self.measure_results = []

        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):

                self.measure_results.append(self.optimize_data_for_chart(row))

                chart_data = dict(
                    data=self.measure_results,
                    labels=self.get_labels_for_chart(),
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation(row['sum_result']))
                )
                self.save_result(row, chart_data)
                print('data for'+str(row['sum_result']))

                print(str(chart_data))
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))


    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)


        return header_map

    def generate_export_item(self, measure_result: MeasureResult):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,

            value=d) for d in data['result']]
