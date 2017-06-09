from app.measurements.base import *
import threading
import app
import eventlet
import datetime
import jsonpickle
from app.models import db_session, Measure as MeasureDB, MeasureResult
from math import ceil


@kernel.service_decorator('field_strength_hp')
class MeasureFieldStrengthHP(Measure):
    name = 'field_strength_hp'
    measure_results = []

    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'det_f', 'interval', 'period',
                            'tracemode_f', 'rbw_vbw_f', 'sweeptime_f', 'ref_level_f', 'inp_att_f']


    def save_result(self, data):
        mr = MeasureResult()
        mr.created_at = datetime.datetime.now()
        mr.results = jsonpickle.encode(data)
        mr.measure_id = self.measure.id
        db_session.add(mr)
        # m2.measure_results.append(mr)
        db_session.commit()

    def save_measure(self, config):
        m = MeasureDB()
        m.workstation_id = self.equipment.workstation_id
        m.config = jsonpickle.encode(config)
        m.created_at = datetime.datetime.now()
        db_session.add(m)
        db_session.commit()
        self.measure = m

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}

        self.equipment_params['start_f'] = self.config['center_f']
        self.equipment_params['stop_f'] = self.config['center_f']

        self.equipment_params['gpib_addr_f'] = self.equipment.ip_addr
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.config['step'] = round((int(self.config['stop_f']) - int(self.config['start_f'])) / 1, 2)

        self.save_measure(self.equipment_params)

        self.equipment_params_json = jsonpickle.encode(self.equipment_params)
        for x in self.call_equipment(self.script_config, self.equipment_params_json):
            continue
        return True

    def do_measure(self):
        # eventlet.spawn(self.run)
        thread = threading.Thread(target=self.run, args=())
        thread.daemon = True
        thread.start()
        return True

    """
    def parse_row(self, row):
        _row = row.decode("utf-8")
        _row = _row.strip("\r\n\t")
        temp = _row.split(': ')
        data = temp[1].split(',')

        result = []
        start = int(self.config['start_f'])
        step = int(self.config['step'])

        for index in range(len(data)):
            x = data[index]
            result.append(dict(freq=(start + (step*index)), value=float(self.process_row_data(x.strip()))))

        return result
    """

    def optimize_data_for_chart(self, row):
        _row = row.decode("utf-8")
        _row = _row.strip("\r\n\t")
        temp = _row.split(': ')
        data = temp[1]

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        return dict(
            datetime=datetime.datetime.fromtimestamp(float(temp[0])).strftime('%Y-%m-%d %H:%M:%S'),
            value=value_compensation + float(data))

    def run(self):
        app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='start'))
        self.measure_results = []

        try:
            for row in self.call_equipment(self.script_measure, self.equipment_params_json):
                self.save_result(row)
                self.measure_results.append(self.optimize_data_for_chart(row))
                app.kernel().socketio.emit('m_' + self.name, self.measure_results)

                eventlet.sleep(0.001)
        except MeasureException as e:
            app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='stop'))

        return ''
