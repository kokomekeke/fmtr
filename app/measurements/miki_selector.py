from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('miki_selector')
class MeasureMikiSELECTOR(Measure):
    print("miki measure")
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

    @staticmethod


    def run(self):
        print("miki running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html',
                                          measure_config=self.get_label_value_map())
        ))

        self.measure_results = []

        equipment = self.get_equipment()  # type: Equipment


        equipment.measure(self.equipment_params) #initialize the miki selector

