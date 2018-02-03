import logging
import logging.handlers
import eventlet
from apscheduler.executors.pool import ThreadPoolExecutor, ProcessPoolExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.background import BackgroundScheduler
from flask import current_app
from flask_script import Command, Shell as FlaskShell, Option
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from pytz import utc
from app.middlewares import MethodMiddleware


class Kernel(Command):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("kernel class derived from the command class")
    app = None
    kernel_registry = None
    services = {}
    service_instances = {}
    environment = None
    workstation = None
    visa_backend = None

    option_list = (
        Option('--env', '-e', dest='environment', default='development'),
        Option('--workstation', '-w', dest='workstation', default='tarnok'),
        Option('--db_name', '-d', dest='db_name', default='fmeter'),
        Option('--visa_backend', '-b', dest='visa_backend', default='@py')
    )

    def __init__(self, app, kernel_registry):

        self.app = app
        self.kernel_registry = kernel_registry

        super().__init__()

    def init_workstation(self, workstation):

        from app.models import Workstation
        self.workstation = Workstation.query.filter_by(slug=workstation).first()
        self.app.logger.info('Initialize workstation: %s' % workstation)

    def run(self, workstation, visa_backend=None, db_name="fmeter", environment="production"):
        self.environment = environment
        if environment not in ["development", "production", "dynamicdb"]:
            message = "{} környezet nem létezik.".format(environment)
            current_app.logger.error(message)
            raise ValueError(message)

        self.app.config.from_object(
            "config.DevConfig" if environment == 'development' else 'config.DynamicDatabaseConfig' if environment == 'dynamicdb' else "config.ProdConfig")

        if environment == 'dynamicdb':
            from config import DynamicDatabaseConfig
            DynamicDatabaseConfig.apply(self.app, db_name)
        current_app.logger.info('Environment configuration is %s, connected to database %s' % (environment, db_name))

        if visa_backend is not None:
            self.app.config.VISA_BACKEND = visa_backend
            self.app.logger.warning('Change VISA backend to %s' % self.app.config.VISA_BACKEND)

        db = SQLAlchemy(self.app)
        self.register_service('db', db)

    def register_service(self, name, service):
        self.app.logger.info("registering service with name: %s" % name)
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
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("server class derived from kernel and command classes")
    socketio = None

    def init_queues(self):
        from app.queuehandler import QueueHandler
        for measurement in self.app.config['MEASUREMENTS']:
            queue_handler = QueueHandler(measurement)
            queue_handler.start_worker()
            self.register_service('queue_handler_' + measurement, queue_handler)

    def run_scheduler(self):
        db = self.service('db')  # type: SQLAlchemy
        jobstores = {
            'default': SQLAlchemyJobStore(engine=db.engine, tablename='scheduled_jobs')
        }
        executors = {
            'default': ThreadPoolExecutor(20),
            'processpool': ProcessPoolExecutor(20)
        }
        job_defaults = {
            'coalesce': True,
            'max_instances': 30
        }
        scheduler = BackgroundScheduler(jobstores=jobstores, executors=executors, job_defaults=job_defaults,
                                        timezone=utc)
        scheduler.start()
        self.register_service('scheduler', scheduler)

    def run(self, visa_backend=None, db_name='fmeter', environment="production", workstation="tarnok"):
        """
        Main entry point of kernel
        :param db_name: Startup parameter, select the database which the system connected (only active in env=dynamicdb)
        :param environment: Startup parameter of system running mode
        :param workstation: Startup parameter, which identifies the host of the system.
        :return:
        """
        applogger = logging.getLogger('app')
        applogger.setLevel('DEBUG')
        rfh = logging.handlers.TimedRotatingFileHandler(filename='logs/app.log', when='D', backupCount=14)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s -in file: %(filename)s -in function: %(funcName)s -on line: %(lineno)d -on thread: %(threadName)s')
        rfh.setFormatter(formatter)
        rfh.setLevel('DEBUG')
        applogger.addHandler(rfh)

        self.kernel_registry.set_current_kernel(self)

        super().run(
            db_name=db_name,
            environment=environment,
            visa_backend=visa_backend,
            workstation=workstation)

        self.init_workstation(workstation)

        eventlet.monkey_patch()
        self.socketio = SocketIO()
        self.socketio.init_app(self.app)
        self.register_blueprints()
        self.register_middlewares()

        self.run_scheduler()
        # TODO: csak szemeteli a logot, milyen infromciótartalma van?
        # print("got this far")
        # TODO: Ez miért van itt? Nem használjuk és nem látható
        werkzeug_logger = logging.getLogger('werkzeug')
        werkzeug_logger.setLevel(logging.ERROR)
        self.init_queues()
        self.socketio.run(self.app, host='0.0.0.0')

        from app.extensions import login_manager
        login_manager.init_app(self.app)

    def register_blueprints(self):
        current_app.logger.info("Registering blueprints ...")
        from app.controllers.home import blueprint as home_blueprint
        from app.controllers.measurements.narda import blueprint as narda_blueprint
        from app.controllers.measurements.occupancy_hp import blueprint as occupancy_hp_blueprint
        from app.controllers.measurements.field_strength_hp import blueprint as field_strength_hp_blueprint
        from app.controllers.measurements.field_strength_ek import blueprint as field_strength_ek_blueprint
        from app.controllers.measurements.field_strength_esmb import blueprint as field_strength_esmb_blueprint
        from app.controllers.measurements.field_strength_esmb_fft import blueprint as field_strength_esmb_fft_blueprint
        from app.controllers.measurements.frequency_ek_fft import blueprint as frequency_ek_fft_blueprint
        from app.controllers.measurements.fft_frequency_corr import blueprint as fft_frequency_corr_blueprint
        from app.controllers.measurements.esmb_fft_frequency_corr import blueprint as esmb_fft_frequency_corr_blueprint
        from app.controllers.measurements.gps_request import blueprint as gps_request_blueprint
        from app.controllers.measurements.urh_band_measure_hp import blueprint as urh_band_measure_hp_blueprint
        from app.controllers.measurements.sat_tandberg import blueprint as sat_tandberg_blueprint
        from app.controllers.measurements.duodem import blueprint as duodem_blueprint
        from app.controllers.workstation_settings.antenna import blueprint as ws_antenna_blueprint
        from app.controllers.workstation_settings.globals import blueprint as ws_globals_blueprint
        from app.controllers.workstation_settings.equipment import blueprint as ws_equipment_blueprint
        from app.controllers.schedule import blueprint as schedule_blueprint
        from app.controllers.measurements.measurements import blueprint as measurements_blueprint

        self.app.register_blueprint(home_blueprint)
        current_app.logger.info("- %s" % home_blueprint)
        self.app.register_blueprint(measurements_blueprint)
        self.app.register_blueprint(narda_blueprint)
        self.app.register_blueprint(occupancy_hp_blueprint)
        self.app.register_blueprint(field_strength_hp_blueprint)
        self.app.register_blueprint(field_strength_ek_blueprint)
        self.app.register_blueprint(field_strength_esmb_blueprint)
        self.app.register_blueprint(field_strength_esmb_fft_blueprint)
        self.app.register_blueprint(frequency_ek_fft_blueprint)
        self.app.register_blueprint(fft_frequency_corr_blueprint)
        self.app.register_blueprint(esmb_fft_frequency_corr_blueprint)
        self.app.register_blueprint(duodem_blueprint)
        self.app.register_blueprint(gps_request_blueprint)
        self.app.register_blueprint(urh_band_measure_hp_blueprint)
        self.app.register_blueprint(sat_tandberg_blueprint)
        self.app.register_blueprint(ws_antenna_blueprint)
        self.app.register_blueprint(ws_globals_blueprint)
        self.app.register_blueprint(ws_equipment_blueprint)
        self.app.register_blueprint(schedule_blueprint)

    def register_middlewares(self):
        self.app.logger.info("registering the middlewares")
        self.app.wsgi_app = MethodMiddleware(self.app.wsgi_app)


class Shell(FlaskShell, Kernel):

    def __init__(self, app, kernel_registry, banner=None, make_context=None, use_ipython=True, use_bpython=True):
        # TODO: csak szemeteli a logot, milyen infromciótartalma van?
        # print("initing the flask shell")
        Shell.__bases__[1].__init__(self, app, kernel_registry)
        Shell.__bases__[0].__init__(self, banner, make_context, use_ipython, use_bpython)

    def run(self,
            db_name,
            visa_backend=None,
            no_ipython=True,
            no_bpython=True,
            environment="production",
            workstation="tarnok",
            no_ptipython=True,
            no_ptpython=True):
        """
        Main entry point of shell
        :param db_name: Startup parameter, select the database which the system connected (only active in env=dynamicdb)
        :param environment: Startup parameter of system running mode
        :param workstation: Startup parameter, which identifies the host of the system.
        :param no_ipython: Startup parameter, flag to enable IPython
        :param no_bpython: Startup parameter, flag to enable BPython
        :return:
        """
        print("running the flask shell")
        self.kernel_registry.set_current_kernel(self)
        Shell.__bases__[1].run(
            db_name=db_name,
            environment=environment,
            visa_backend=visa_backend,
            workstation=workstation
        )
        self.init_workstation(workstation)
        Shell.__bases__[0].run(self, no_ipython, no_bpython, no_ptipython, no_ptpython)
