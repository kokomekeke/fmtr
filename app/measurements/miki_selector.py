from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('miki_selector')
class MeasureMikiSELECTOR(Measure):
    print("miki measure start")
    SHIFT_NUMBER = 0
    name = 'miki_selector'
    measure_results = []
    amp_k_fact = 0

    equipment_param_keys = [ 'interval', 'period', 'ant_addr_f']

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in esmb" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr

        super().config_equipment(self.equipment_params)

