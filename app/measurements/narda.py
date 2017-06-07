from app.measurements.base import *
import threading
import app
import eventlet
import datetime
import jsonpickle
from app.models import db_session, Measure as MeasureDB, MeasureResult
import copy
from math import ceil

@kernel.service_decorator('narda')
class MeasureNarda(Measure):
    name = 'narda'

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
        config['ip_addr_f'] = self.equipment.ip_addr
        config['port_f'] = self.equipment.port
        config['step'] = round((int(config['stop_f']) - int(config['start_f'])) / int(config['no_val_f']), 2)

        self.config = config

        self.save_measure(config)

        p = copy.deepcopy(self.config)
        if 'antenna' in p:
            del p['antenna']

        params = jsonpickle.encode(p)
        for x in self.call_equipment(self.script_config, params):
            continue
        return True

    def do_measure(self):
        # eventlet.spawn(self.run)
        thread = threading.Thread(target=self.run, args=())
        thread.daemon = True
        thread.start()
        return True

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

    def process_row_data(self, value):
        return round(float(value) + float(107) + float(self.config['antenna'].k_factor), 2)

    def chunks(self, l, n):
        """Yield successive n-sized chunks from l."""
        for i in range(0, len(l), n):
            yield l[i:i + n]

    def optimize_data_for_chart(self, data):
        chart_data = []
        data_len = len(data)
        target_len = 400

        chunks_len = ceil(data_len/target_len)

        for chunk in self.chunks(data, chunks_len):
            print(chunk)
            chart_data.append(max(chunk))

        return chart_data

    def run(self):
        app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='start'))

        p = copy.deepcopy(self.config)
        if 'antenna' in p:
            del p['antenna']

        params = jsonpickle.encode(p)
        for row in self.call_equipment(self.script_measure, params):
            data = self.parse_row(row)

            self.save_result(data)

            # chart_data = self.optimize_data_for_chart(data)
            app.kernel().socketio.emit('m_' + self.name, data)

            eventlet.sleep(0.001)

        app.kernel().socketio.emit('m_' + self.name + '_status', dict(status='stop'))

        return ''
