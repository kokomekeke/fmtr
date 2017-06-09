from app.measurements.base import *
import threading
import app
import eventlet
import datetime
import jsonpickle
from app.models import db_session, Measure as MeasureDB, MeasureResult
from math import ceil


@kernel.service_decorator('narda')
class MeasureNarda(Measure):
    name = 'narda'
    equipment_param_keys = ['start_f', 'stop_f', 'rbw_f', 'vbw_f', 'vbw_mode_f', 'avg_f',
                              'avg_stat', 'interval', 'period',
                             'avg_mode_f', 'avg_f', 'avg_time_f', 'ref_level_f', 'tracemode_f', 'det_f', 'no_val_f']

    def save_result(self, data):
        mr = MeasureResult()
        mr.created_at = datetime.datetime.now()
        mr.results = data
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

        self.equipment_params['ip_addr_f'] = self.equipment.ip_addr
        self.equipment_params['port_f'] = self.equipment.port
        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        self.config['step'] = round((int(self.config['stop_f']) - int(self.config['start_f'])) / int(self.config['no_val_f']), 2)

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

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        for index in range(len(data)):
            x = data[index]
            result.append(dict(freq=(start + (step*index)), value=round(float(x) + value_compensation, 2)))

        return result
    """

    def optimize_data_for_chart(self, row):
        _row = row.decode("utf-8")
        _row = _row.strip("\r\n\t")
        temp = _row.split(': ')
        data = temp[1].split(',')

        start = int(self.config['start_f'])
        step = int(self.config['step'])

        value_compensation = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)

        chart_data = []
        data_len = len(data)
        target_len = 400

        chunks_len = ceil(data_len/target_len)

        index = 0
        if data_len < target_len * 2:
            for v in data:
                chart_data.append(dict(
                    freq=(start + (step*index)),
                    value=value_compensation + float(v))
                )
                index += 1
        else:
            for chunk in self.chunks(data, chunks_len):
                chart_data.append(dict(
                    freq=(start + (step*index)),
                    value=value_compensation + max([float(i) for i in chunk]))
                )
                index += 1

        return chart_data

    def run(self):
        max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.config['antenna'].k_factor)
        app.kernel().socketio.emit('m_' + self.name + '_status', dict(
            status='start',
            max=max,
            min=max-140
        ))

        try:
            for row in self.call_equipment(self.script_measure, self.equipment_params_json):
                self.save_result(row)
                chart_data = self.optimize_data_for_chart(row)
                app.kernel().socketio.emit('m_' + self.name, chart_data)

                eventlet.sleep(0.001)
        except MeasureException as e:
            app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='stop'))

        return ''
