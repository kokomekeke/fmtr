import app
import subprocess
from app.exceptions import *
import datetime
import importlib
from equipments.equipment_base import Equipment
from app.models import db_session, Measure as MeasureDB, MeasureResult
import jsonpickle
import threading

kernel = app.kernel()


class Measure:
    equipment = None
    equipment_db = None
    is_working = False
    name = None
    measure = None
    script_config = 'config.py'
    script_measure = 'measure.py'
    config = None
    equipment_params = None
    equipment_params_json = None
    SHIFT_NUMBER = 107.0

    def __init__(self):
        super().__init__()
        self.equipment_db = kernel.workstation.equipments.filter_by(slug=self.name).first()

    def get_equipment(self):
        if self.equipment is None:
            importlib.import_module('equipments.'+kernel.environment+'.'+self.name)
            self.equipment = kernel.service(self.name + '_eq')  # type: Equipment
        return self.equipment

    def config_equipment(self, parameters):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')
        self.is_working = True

        self.save_measure(self.equipment_params)
        equipment = self.get_equipment()
        equipment.enable_logging()
        equipment.config(parameters)
        self.is_working = False

    """
    def call_equipment(self, script, *args):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')

        self.is_working = True

        with open('equipment_calls.log', 'a') as f:
            f.write(datetime.datetime.now().isoformat() + ' - equipment: ' + self.name + ', script: ' + script + ', args: ' + str(args) + "\n")

        popen = subprocess.Popen(
            [
                'python3',
                self.equipment_scripts_folder + '/' + self.name + '/' + kernel.environment + '/' + script,
                *args
            ],
            stdout=subprocess.PIPE)
        for stdout_line in iter(popen.stdout.readline, b''):
            # print(stdout_line)
            yield stdout_line

        self.is_working = False

        popen.wait()

        if popen.returncode != 0:
            raise MeasureException('Hibás konfiguráció.')

        return True
    """

    def chunks(self, l, n):
        """Yield successive n-sized chunks from l."""
        for i in range(0, len(l), n):
            yield l[i:i + n]

    def save_result(self, data):
        mr = MeasureResult()
        mr.created_at = datetime.datetime.now()
        mr.results = str(data)
        mr.measure_id = self.measure.id
        db_session.add(mr)
        # m2.measure_results.append(mr)
        db_session.commit()

    def save_measure(self, config):
        m = MeasureDB()
        m.workstation_id = self.equipment_db.workstation_id
        m.config = jsonpickle.encode(config)
        m.created_at = datetime.datetime.now()
        db_session.add(m)
        db_session.commit()
        self.measure = m

    def do_measure(self):
        # eventlet.spawn(self.run)
        thread = threading.Thread(target=self.run, args=())
        thread.daemon = True
        thread.start()
