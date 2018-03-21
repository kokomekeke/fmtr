from app.measurements.base import *
import app
import eventlet
import datetime

from app.models import Antenna
from equipments.equipment_base import Equipment
from statistics import median
from app.label_map import LabelMap
from app.utils import hertz as format_hertz
from app import render_without_request


@kernel.service_decorator('field_strength_hp')
class MeasureServiceFieldStrengthHP(MeasureService):
    print("hp fielnd strength measure class")
    name = 'field_strength_hp'
    measure_results = []

    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'det_f', 'interval', 'period',
                            'tracemode_f', 'rbw_vbw_f', 'ref_level_f', 'inp_att_f']

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configing hp field strength measure")
        self.config = config
        self.config['start_f'] = self.config['stop_f'] = self.config['center_f']
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        print("optiming data for hp field ctrength")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
        )

    def get_labels_for_chart(self):
        print("getting labels for charts in hp field strength ")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing additional calculations in hp field strength")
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
        print("running hp field strength measure")
        result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
        edges = {'max': result_max, 'min': result_max - 140} #TODO GET back min result properly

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
                chart_data = dict(
                    data=self.measure_results,
                    labels=self.get_labels_for_chart(),
                    sweep_time=float(row['sweep_time']) * 1000,
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations',
                                                                        self.get_additional_calculation(
                                                                            self.measure_results))
                )
                self.save_result(row, chart_data)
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
            value=d) for d in data['result']]


    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [datetime.datetime.fromtimestamp(data['time']).strftime('%H:%M:%S')] + [data['result']]