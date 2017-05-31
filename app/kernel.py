from app.models import db
from flask_socketio import SocketIO
from app.controllers.home import blueprint as home_blueprint
from app.controllers.narda import blueprint as narda_blueprint
import eventlet
eventlet.monkey_patch()

class Kernel():
    app = None
    socketio = None

    def __init__(self, app, config_object):
        self.app = app
        self.socketio = SocketIO()
        self.app.config.from_object(config_object)
        self.socketio.init_app(self.app)

        db.init_app(self.app)

        self.app.register_blueprint(home_blueprint)
        self.app.register_blueprint(narda_blueprint)

    def run(self):
        self.socketio.run(self.app)
