import tempfile
import unittest

import os

import fmeter
from fmeter import KernelRegistry
from fmeter.kernel import Kernel, Server


class FlaskAppTestCase(unittest.TestCase):

    def setUp(self):
        try:
            self.kernel_registry = KernelRegistry()
            self.kernel = Server(fmeter.flask_app, self.kernel_registry)
            self.db_fd, self.kernel.app.config['DATABASE'] = tempfile.mkstemp()
            self.kernel.app.testing = True
            self.app = self.kernel.app.test_client()
            with self.kernel.app.app_context():
                self.kernel.run(
                    environment='development',
                    workstation='hun_tarnok_khrh',
                    visa_backend='../equipments/fmeter.yaml@sim'
                )
        except BaseException as e:
            print(e)


    # def tearDown(self):
    #     self.kernel.shutdown()
    #     os.close(self.db_fd)
    #     os.unlink(self.kernel.fmeter.config['DATABASE'])

    # def test_equipments_index(self):
    #     rv = self.fmeter.get('/')
    #     assert b'No entries here so far' in rv.data

    def test_login_logout(self):
        rv = self._login('admin', 'qwe123')
        print(rv.data)
        assert b'You were logged in' in rv.data
        rv = self._logout()
        print(rv.data)
        assert b'You were logged out' in rv.data
        rv = self._login('monitor', 'qwe123')
        print(rv.data)
        assert b'Invalid username' in rv.data

    def _login(self, username, password):
        return self.app.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def _logout(self):
        return self.app.get('/logout', follow_redirects=True)


if __name__ == '__main__':
    unittest.main()