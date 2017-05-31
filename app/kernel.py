from app.models import db
from flask_socketio import SocketIO
from app.controllers.home import blueprint as home_blueprint
from app.controllers.narda import blueprint as narda_blueprint
from flask_script import Command, Shell as FlaskShell
import eventlet


class Kernel:
    app = None

    def __init__(self, app, config_object):
        self.app = app
        self.app.config.from_object(config_object)
        db.init_app(self.app)
        super().__init__()


class Server(Kernel, Command):
    socketio = None

    def run(self):
        eventlet.monkey_patch()
        self.socketio = SocketIO()
        self.socketio.init_app(self.app)
        self.app.register_blueprint(home_blueprint)
        self.app.register_blueprint(narda_blueprint)

        self.socketio.run(self.app)


class Shell(FlaskShell, Kernel):

    def __init__(self, app, config_object, banner=None, make_context=None, use_ipython=True, use_bpython=True):
        Shell.__bases__[1].__init__(self, app, config_object)
        Shell.__bases__[0].__init__(self, banner, make_context, use_ipython, use_bpython)
