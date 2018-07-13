import unittest

import app as application
from app import KernelRegistry
from app.kernel import Server

from app.exporters.base_measurement import ExportCompressor

class BasicTests(unittest.TestCase):

    # executed prior to each test
    def setUp(self):
        self.kernel_registry = KernelRegistry()

    # executed after each test
    def tearDown(self):
        self.socketio.stop()


    def test_main_page(self):
        with application.flask_app.app_context():
            self.server = Server(application.flask_app, self.kernel_registry)

            self.server.run(workstation='tarnok', environment='development')

            response = application.flask_app.get('/', follow_redirects=True)
            self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()