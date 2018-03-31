import tempfile
import unittest

import os

import app
from app import KernelRegistry
from app.kernel import Kernel, Server
from app.measurements.narda import MeasureServiceNarda
from app.models import Equipment


class MeasurementTestCase(unittest.TestCase):

    def setUp(self):

        self.service = MeasureServiceNarda(equipment_entity=Equipment(
            id=1,
            workstation_id=1,
            name='Test equipment Narda',
            slug='narda',
            is_working=False,
            ip_addr='1.1.1.1',
            port='1111'
        ))


    def test_run(self):
        self.service.run()

if __name__ == '__main__':
    unittest.main()