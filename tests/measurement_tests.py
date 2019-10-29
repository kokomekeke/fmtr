import tempfile
import unittest

import os
from threading import Thread

from eventlet.green import time

import fmeter
from fmeter import KernelRegistry
from fmeter.kernel import Kernel, Server

# from fmeter.measurements.narda import MeasureServiceNarda
# from fmeter.models import Equipment
from fmeter.models import Measure


class MeasurementTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(self):
        super().setUpClass()
        self.kernel_registry = KernelRegistry()
        self.kernel = Server(fmeter.flask_app, self.kernel_registry)
        self.db_fd, self.kernel.app.config['DATABASE'] = tempfile.mkstemp()
        self.kernel.app.testing = True
        self.app = self.kernel.app.test_client()

        with self.kernel.app.app_context():
            self.kernel.environment = 'development'
            self.kernel.initial_logging()
            self.kernel.setup_configuration(workstation='hun_tarnok_khrh', environment='development')
            self.kernel.init_persistence()
            self.kernel.init_workstation(workstation='hun_tarnok_khrh')
            self.kernel.setup_application_logging()
            self.kernel.initialize_access_protection()
            self.kernel.init_socket_communication()
            self.kernel.register_blueprints()
            self.kernel.register_middlewares()
            self.kernel.run_scheduler()
            self.kernel.init_queues()
            # self.socketio.run(self.fmeter, host=self.fmeter.config['SOCKET_HOST'])

    def _run_measurement(self, equipment_slug, measure_entity_id: int, equipment_config: dict):
        service = self.kernel.service(equipment_slug)
        with self.kernel.app.app_context():
            from fmeter.models import db_session
            from fmeter.models import Measure
            service.set_measure(db_session.query(Measure).get(measure_entity_id))
            self.kernel.environment = 'development'
            service.config_equipment(config=equipment_config)
            print('Measurement run: %s' % self.service.config)
            service.do_measure()

    def test_run_narda(self):
        self._run_measurement(equipment_slug='narda', measure_entity_id=1, equipment_config={
            'start_f': 1000,
            'stop_f': 1001,
            'rbw_f': 1002,
            'vbw_f': 1003,
            'vbw_mode_f': 1004,
            'avg_f': 1005,
            'interval': 10,
            'period': 10,
            'antenna': 1,
            'avg_mode_f': 1007,
            'avg_time_f': 100,
            'ref_level_f': 1200,
            'tracemode_f': 234,
            'det_f': 10,
            'no_val_f': 500
        })

if __name__ == '__main__':
    unittest.main()
