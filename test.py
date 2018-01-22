import os
import unittest
import app
from app import kernel
import flask
import flask_socketio
import eventlet
from flask_socketio import SocketIO
import logging
from app.kernel import Server
from app import KernelRegistry
class BasicTests(unittest.TestCase):

    # executed prior to each test
    def setUp(self):
        kernel_registry = KernelRegistry()
        server = Server(app.flask_app,kernel_registry)
        server.run()
    # executed after each test
    def tearDown(self):
        self.socketio.stop()


    def test_main_page(self):
        response = app.get('/', follow_redirects=True)
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()