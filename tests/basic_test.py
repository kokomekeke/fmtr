import unittest

import fmeter as application
from fmeter import KernelRegistry
from fmeter.kernel import Server


class BasicTests(unittest.TestCase):

    # executed prior to each test
    def setUp(self):
        with application.flask_app.app_context():
            self.kernel_registry = KernelRegistry()
            self.server = Server(application.flask_app, self.kernel_registry)
            self.server.run(
                workstation='hun_tarnok_khrh',
                environment='staging',
                disable_is_working=True,
                disable_db_replication=True,
                disable_scheduler=False
            )

    # executed after each test
    def tearDown(self):
        self.socketio.stop()

    def test_main_page(self):
        with application.flask_app.app_context():

            print("Testing root path of webserver")

            response = application.flask_app.get('/', follow_redirects=True)
            self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
