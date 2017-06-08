import app
import subprocess
from app.exceptions import *
import datetime

kernel = app.kernel()


class Measure:
    equipment_scripts_folder = 'equipments'
    is_working = False
    name = None
    equipment = None
    measure = None
    script_config = 'config.py'
    script_measure = 'measure.py'
    config = None
    equipment_params = None
    equipment_params_json = None
    SHIFT_NUMBER = 107.0

    def __init__(self):
        super().__init__()
        self.equipment = kernel.workstation.equipments.filter_by(slug=self.name).first()

    def config_equipment(self, config):
        pass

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

        popen.poll()

        if popen.returncode != 0:
            raise MeasureException('Hibás konfiguráció.')

        return True

    def chunks(self, l, n):
        """Yield successive n-sized chunks from l."""
        for i in range(0, len(l), n):
            yield l[i:i + n]

