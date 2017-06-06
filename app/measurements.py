import threading
import app
import eventlet
import datetime
import jsonpickle
import subprocess
from app.exceptions import *
from app.models import db, db_session, Equipment, Measure as MeasureDB, MeasureResult

kernel = app.kernel()

class Measure:
    equipment_scripts_folder = 'equipments'
    is_working = False

    def config_equipment(self, config):
        pass

    def call_equipment(self, script, *args):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')

        self.is_working = True

        popen = subprocess.Popen(['python3', self.equipment_scripts_folder+'/'+script, *args], stdout=subprocess.PIPE)
        for stdout_line in iter(popen.stdout.readline, b''):
            # print(stdout_line)
            yield stdout_line

        self.is_working = False
        return True


@kernel.service_decorator('narda')
class MeasureNarda(Measure):
    name = 'narda'
    equipment = None
    measure = None
    script_config = 'narda/config.py'
    script_config_sandbox = 'narda/config_faker.py'
    script_measure = 'narda/measure.py'
    script_measure_sandbox = 'narda/measure_faker.py'
    config = None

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
        m.workstation_id = self.config['equipment'].workstation_id
        m.config = jsonpickle.encode(config)
        m.created_at = datetime.datetime.now()
        db_session.add(m)
        db_session.commit()
        self.measure = m

    def config_equipment(self, config):
        config['ip_addr_f'] = config['equipment'].ip_addr
        config['port_f'] = config['equipment'].port
        config['step'] = round((int(config['stop_f']) - int(config['start_f'])) / int(config['no_val_f']), 2)

        self.config = config
        self.equipment = config['equipment']

        self.save_measure(config)

        params = jsonpickle.encode(config)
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
        # return list(map(lambda x: float(self.process_row_data(x.strip())), data))

    def process_row_data(self, value):
        return round(float(value) + float(107) + float(self.equipment.k_factor), 2)

    def run(self):
        params = jsonpickle.encode(self.config)
        for row in self.call_equipment(self.script_measure, params):
            data = self.parse_row(row)
            self.save_result(data)
            app.kernel().socketio.emit('m_' + self.name, data)
            eventlet.sleep(0.001)

        return ''
