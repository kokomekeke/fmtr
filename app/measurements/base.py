import app
import subprocess
from app.exceptions import *

kernel = app.kernel()


class Measure:
    equipment_scripts_folder = 'equipments'
    is_working = False
    name = None

    def config_equipment(self, config):
        pass

    def call_equipment(self, script, *args):
        if self.is_working:
            raise MeasureException('Az eszköz foglalt.')

        self.is_working = True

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
        return True
