import threading
import app
from random import randint
import eventlet
import json
import subprocess
import time
from app.exceptions import *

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
            print(stdout_line)
            yield stdout_line

        self.is_working = False
        return True


@kernel.service_decorator('narda')
class MeasureNarda(Measure):
    name = 'narda'
    equipment = 'narda'
    ip_addr = '10.0.0.2'
    port = '55555'
    script_config = 'narda/config.py'
    script_measure = 'narda/measure.py'
    config = None

    def store_in_db(self, data):
        return

    def config_equipment(self, config):
        self.config = config
        params = json.dumps(config)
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
        return list(map(lambda x: float(x.strip()), data))


    def run(self):
        # TODO data = call_gadget() műszeradatok
        params = json.dumps(self.config)
        for row in self.call_equipment(self.script_measure, params):
            app.kernel().socketio.emit('m_' + self.name, {
                "dbm": self.parse_row(row)
            })
            eventlet.sleep(1)

        # self.store_in_db(data)
        return ''
