from flask import Flask
from app.models import db
from flask_socketio import SocketIO, emit
from app.controllers.main import main_blueprint

class Kernel():
    app = None
    socketio = None

    def __init__(self, config_object):
        self.app = Flask(__name__)
        self.socketio = SocketIO()
        self.app.config.from_object(config_object)
        self.socketio.init_app(self.app)
        db.init_app(self.app)

        self.app.register_blueprint(main_blueprint)
        self.init_socket()

    def init_socket(self):
        @self.socketio.on('my event')
        def test_message(message):
            # print(message)
            emit('other event', {'data': 'got it!'})



    def run(self):
        self.socketio.run(self.app)
