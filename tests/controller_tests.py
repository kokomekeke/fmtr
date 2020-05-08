import json
import tempfile
import unittest

import os
from threading import Thread

import datetime
from eventlet.green import time

import fmeter
from fmeter import KernelRegistry
from fmeter.controllers.measurements.measurements import schedule_related_forms, generate_scheduler_forms
from fmeter.forms.scheduler_form import SchedulerForm
from fmeter.kernel import Kernel, Server

# from fmeter.measurements.narda import MeasureServiceNarda
# from fmeter.models import Equipment
from fmeter.measurements.factory import MeasureFactory
from fmeter.models import Measure, db_session


class ControllerTestCase(unittest.TestCase):
    SIMPLE_MEASURE_SLUG = 'narda'
    SIMPLE_SCHEDULER_FORM_DATA = {
        'run_date': datetime.datetime.now()
    }

    COMPOSITE_MEASURE_SLUG = 'frequency_ek_fft'
    COMPOSITE_SCHEDULER_FORM_DATA = {
        'run_date': datetime.datetime.now()
    }

    HELPER_MEASURE_SLUG = 'field_strength_ek'
    HELPER_SCHEDULER_FORM_DATA = {
        'run_date': datetime.datetime.now()
    }

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.kernel_registry = KernelRegistry()
        cls.kernel = Server(fmeter.flask_app, cls.kernel_registry)
        cls.db_fd, cls.kernel.app.config['DATABASE'] = tempfile.mkstemp()
        cls.kernel.app.testing = True
        cls.app = cls.kernel.app.test_client()

        with cls.kernel.app.app_context() as ctx:
            cls.kernel.environment = 'development'
            cls.kernel.initial_logging()
            cls.kernel.setup_configuration(workstation='hun_tarnok_khrh', environment='development')
            cls.kernel.init_persistence()
            cls.kernel.init_workstation(workstation='hun_tarnok_khrh')
            cls.kernel.setup_application_logging()
            cls.kernel.initialize_access_protection()
            cls.kernel.init_socket_communication()
            cls.kernel.register_blueprints()
            cls.kernel.register_middlewares()
            cls.kernel.run_scheduler()
            cls.kernel.init_queues()

            # self.socketio.run(self.fmeter, host=self.fmeter.config['SOCKET_HOST'])
            cls.kernel.socketio = cls.kernel.socketio.test_client(cls.kernel.app)

    def setUp(self):
        super().setUp()
        narda_measure_entity = Measure(
            workstation_id=1,
            equipment_id=1,
            run_time=25,
            name='test_narda_0',
            major=True,
            created_at=datetime.datetime.now(),
            config=json.dumps({
                "avg_time_f": 60,
                "period": 1,
                "ref_level_f": "-10",
                "tracemode_f": "ACT",
                "vbw_f": "100",
                "antenna": 1,
                "interval": 10,
                "avg_stat": "False",
                "vbw_mode_f": "False",
                "k_factor": 20.9,
                "det_f": "RMS",
                "auto_export": False,
                "stop_f": 1000000,
                "avg_f": "4",
                "rbw_f": "30",
                "ip_addr_f": "10.0.1.7",
                "port_f": "55555",
                "start_f": 800000,
                "sweep_time": 100,
                "no_val_f": 6001,
                "avg_mode_f": "NUMBER"
            })
        )
        db_session.add(narda_measure_entity)
        db_session.commit()
        self.simple_measurement_id = narda_measure_entity.id

        ek_measure_entity = Measure(
            workstation_id=1,
            equipment_id=5,
            run_time=15,
            name='test_ek_0',
            major=True,
            created_at=datetime.datetime.now(),
            config=json.dumps({
                "meas_time_f": 200,
                "period": 1,
                "antenna": 1,
                "frequency_f": 873000,
                "bw_f": 8000,
                "interval": 10,
                "k_factor": 20.9,
                "dem_f": "AM",
                "auto_export": False,
                "port_f": "ASRL/dev/ttyS1"
            })
        )
        db_session.add(ek_measure_entity)
        db_session.commit()
        self.helper_measurement_id = ek_measure_entity.id

        ek_fft_measure_entity = Measure(
            workstation_id=1,
            equipment_id=7,
            run_time=25,
            name='test_ek_fft_measure_entity_0',
            major=True,
            created_at=datetime.datetime.now(),
            config=json.dumps({
                "antenna": 1,
                "window_f": "HANNING",
                "ek_id": self.helper_measurement_id,
                "start_f": 872900.0,
                "delay_time": "10",
                "obw": {"py/reduce": [{"py/type": "decimal.Decimal"}, {"py/tuple": ["99.00"]}, None, None, None]},
                "k_factor": 20.9,
                "no_val_f": 801,
                "auto_export": False,
                "span_f": 200,
                "avg_time_f": 10,
                "ek895_fft_mixer": 0.0,
                "frequency_f": 873000,
                "interval": 10,
                "freq_fft_f": 12000,
                "avg_mode_f": "LINEAR",
                "gpib_addr_f": "8",
                "stop_f": 873100.0
            })
        )
        db_session.add(ek_fft_measure_entity)
        db_session.commit()
        self.composite_measurement_id = ek_fft_measure_entity.id

    def tearDown(self):
        super().tearDown()
        narda_measure_entity = db_session.query(Measure).get(self.simple_measurement_id)
        ek_measure_entity = db_session.query(Measure).get(self.helper_measurement_id)
        ek_fft_measure_entity = db_session.query(Measure).get(self.composite_measurement_id)
        db_session.delete(narda_measure_entity)
        db_session.delete(ek_measure_entity)
        db_session.delete(ek_fft_measure_entity)
        db_session.commit()

    def test_generate_scheduler_forms_simple(self):
        with self.kernel.app.app_context():
            measure_service = self.kernel.service(self.SIMPLE_MEASURE_SLUG)
            form = SchedulerForm(),
            forms = dict()
            generate_scheduler_forms(measure_service=measure_service, forms=forms)

    def test_schedule_related_forms_simple(self):
        with self.kernel.app.app_context():
            measure_service = self.kernel.service(self.SIMPLE_MEASURE_SLUG)
            measure_entity = db_session.query(Measure).get(self.simple_measurement_id)
            form = SchedulerForm(data=self.SIMPLE_SCHEDULER_FORM_DATA),
            forms = dict()
            schedule_related_forms(
                measure_service=measure_service,
                measure_entity=measure_entity,
                form=form,
                forms=forms)

    def test_generate_scheduler_forms_composite(self):
        with self.kernel.app.app_context():
            measure_service = self.kernel.service(self.COMPOSITE_MEASURE_SLUG)
            form = SchedulerForm(),
            forms = dict()
            generate_scheduler_forms(measure_service=measure_service, forms=forms)

    def test_schedule_related_forms_composite(self):
        with self.kernel.app.app_context():
            with self.kernel.app.test_request_context(data=self.COMPOSITE_SCHEDULER_FORM_DATA):
                measure_service = self.kernel.service(self.COMPOSITE_MEASURE_SLUG)
                measure_entity = db_session.query(Measure).get(self.composite_measurement_id)
                form = SchedulerForm(data=self.COMPOSITE_SCHEDULER_FORM_DATA),
                forms = dict()
                forms[self.HELPER_MEASURE_SLUG] = SchedulerForm(data=self.HELPER_SCHEDULER_FORM_DATA)
                schedule_related_forms(
                    measure_service=measure_service,
                    measure_entity=measure_entity,
                    form=form,
                    forms=forms)


if __name__ == '__main__':
    unittest.main()
