from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
from flask_script import Command, Shell as FlaskShell, Option
import eventlet


class Kernel(Command):
    app = None
    kernel_registry = None
    services = {}
    service_instances = {}
    environment = None

    option_list = (
        Option('--env', '-e', dest='environment', default='development'),
    )

    def __init__(self, app, kernel_registry):
        self.app = app
        self.kernel_registry = kernel_registry

        super().__init__()

    def run(self, environment):
        self.environment = environment
        self.app.config.from_object("config.DevConfig" if environment == 'development' else "config.ProdConfig")

        db = SQLAlchemy(self.app)
        self.register_service('db', db)

    def register_service(self, name, service):
        if isinstance(service, object):
            self.service_instances[name] = service
            self.services[name] = service.__class__
        else:
            self.services[name] = service

    def service(self, name):
        if name not in self.service_instances:
            self.service_instances[name] = self.services[name]()

        return self.service_instances[name]

    def service_decorator(self, name, **options):
        def decorator(f):
            self.register_service(name, f())
            return f
        return decorator


class Server(Kernel, Command):
    socketio = None

    def run(self, environment):
        super().run(environment)
        self.kernel_registry.set_current_kernel(self)
        eventlet.monkey_patch()
        self.socketio = SocketIO()
        self.socketio.init_app(self.app)
        from app.controllers.home import blueprint as home_blueprint
        from app.controllers.narda import blueprint as narda_blueprint
        self.app.register_blueprint(home_blueprint)
        self.app.register_blueprint(narda_blueprint)

        self.socketio.run(self.app)


class Shell(FlaskShell, Kernel):

    def __init__(self, app, kernel_registry, banner=None, make_context=None, use_ipython=True, use_bpython=True):
        Shell.__bases__[1].__init__(self, app, kernel_registry)
        Shell.__bases__[0].__init__(self, banner, make_context, use_ipython, use_bpython)

    def run(self, no_ipython, no_bpython, environment):
        self.kernel_registry.set_current_kernel(self)
        Shell.__bases__[1].run(self, environment)
        Shell.__bases__[0].run(self, use_ipython, use_bpython)
