from statistics import median

from flask import current_app

from app.measurements.base import *
import app
import eventlet
import datetime, time

from app.models import Antenna
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('field_strength_ek')
class MeasureServiceFieldStrengthEK(MeasureService):
    print("field strength measure class")
    SHIFT_NUMBER = 0
    name = 'field_strength_ek'
    measure_results = []

    equipment_param_keys = ["frequency_f", "meas_time_f", "bw_f", "dem_f", "interval", "period"]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configinq equipment in field strength ek")
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor

        print('after ek parameter')
        super().config_equipment(self.equipment_params)
        print('ek success config')

    def optimize_data_for_chart(self, row):
        print("optimizing data for chart in ek")
        data = row['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ek")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    @staticmethod
    def get_additional_calculation(data):
        print("doing addtiional calculations in esmb")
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
        current_app.logger.info("Run measurement '%s'" % self.name)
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
                current_app.logger.info('%s: %s -> %s' % (self.name, self.equipment_params, row))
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
                current_app.logger.debug('data for' + str(row))
                current_app.logger.debug(str(chart_data))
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
