import glob
import logging
import signal

from sqltap.wsgi import SQLTapMiddleware
from app.middlewares import StaticMiddleware

import sys
import threading

import time

import os
import traceback
from datetime import datetime
from logging.handlers import RotatingFileHandler

# from app import DbHandler
from app.services import DbHandlerService
from app.common import LoggableMixin

import base64

import coloredlogs
import eventlet
from apscheduler.executors.pool import ProcessPoolExecutor
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.background import BackgroundScheduler
from flask import current_app
from flask import session
from flask import redirect
from flask import url_for
from flask import request
from flask_login import current_user
from flask_script import Command
from flask_script import Shell as FlaskShell
from flask_script import Option
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from pytz import utc


from app.exceptions import ApplicationException
from app.middlewares import MethodMiddleware
from app.controllers.error import register_error_views

from app.services import (
    IsWorkingService,
    CleanupService,
    SystemClockService,
    AutoExportService,
    BackupService
)


class Kernel(Command, LoggableMixin):
    app = None
    kernel_registry = None
    services = {}
    service_instances = {}
    environment = None
    workstation = None
    visa_backend = None
    max_que_id = None

    def __init__(self, app, kernel_registry):

        self.app = app
        self.kernel_registry = kernel_registry
        self.kernel_registry.set_current_kernel(self)

        super().__init__()

    @property
    def state(self):
        return 'running'

    def create_logger(self, level=logging.DEBUG) -> logging.Logger:
        return self.app.logger

    def run(self, **kwargs):

        self.initial_logging()

        self.startup_parameter_validation(kwargs)

        # Konfiguráció beállítása a config.py-ból
        self.app.logger.info('Initialize configuration variables')
        self.setup_configuration(**kwargs)

        # Indítási paraméterek leképezése és beállítása
        self.app.logger.info('Override configuration variables from startup parameters')
        self.override_configuration_from_startup_parameters(**kwargs)

        # Adatbázis szervíz inicializálása
        self.app.logger.info('Initialize database')
        self.init_persistence()

        if 'workstation' in kwargs:
            # Állomásvezérlő beállítás
            self.app.logger.info('Initialize workstation')
            self.init_workstation(workstation=kwargs['workstation'])

        self.setup_application_logging()

        self.initialize_access_protection()

        self.setup_error_log()
        self.setup_scheduler_log()

    def initialize_access_protection(self):
        from flask_login import LoginManager
        from flask_principal import Principal, Permission, identity_loaded

        # Flask-Login modul inicializálása
        login_manager = LoginManager(app=self.app)

        # FMeter felület használata a Belépéshez
        login_manager.login_view = "auth.login"

        # Principal(app)
        auth_logger = self.app.logger

        # Felhasználók betöltése az adatbázisból
        @login_manager.user_loader
        def load_user(user_id):
            from app.models import db_session
            from app.models import User
            return db_session.query(User).get(user_id)

        # API kulcs alapján fejlécből is beállítható authentikációs token.
        @login_manager.request_loader
        def load_user_from_request(request):
            from app.models import db_session
            from app.models import User

            # Először megpróbálunk api_key alapján url argból bejelentkezni
            api_key = request.args.get('api_key')
            if api_key:
                user = db_session.query(User).filter_by(api_key=api_key).first()
                if user:
                    return user

            # Ha nem iskerült, akkor megpróbáljuk HTTP authorizációs fejléc alapján
            api_key = request.headers.get('Authorization')
            if api_key:
                api_key = api_key.replace('Basic ', '', 1)
                try:
                    api_key = base64.b64decode(api_key)
                except TypeError:
                    pass
                user = db_session.query(User).filter_by(api_key=api_key).first()
                if user:
                    return user

            # None, ha minden erőfeszítésünket bukás kísérte
            return None

        @self.app.before_first_request
        def force_logout_users():
            """
            Dropping users after server reload
            disabled in development environments due to frequent restart
            :return:
            """
            from app.models import db_session
            from app.models import User

            force_logout_disabled = [
                "STAGING",
                "DEVELOPMENT",
                "DEPLOYMENT"
            ]

            if current_app.config['NAME'] not in force_logout_disabled:
                from app.service_requests import new_event_log
                session.clear()

                for row in db_session.query(User):
                    if row.authenticated:
                        new_event_log(
                            message=f"Szerver újraindítás során {row.username } felhasználó automatikusan kiléptetve.",
                            type_slug='user_logged_out'
                        )
                    row.authenticated = False
                db_session.commit()
                current_app.logger.info("Users logged out...")

        @self.app.before_request
        def check_route_access():
            """
            Checking for auth on every request
            Routes can be whitelisted with @public_route decorator ( app.utils )
            :return: Unauthorized access is redirected to login page
            """
            if request.endpoint and (request.endpoint.startswith('static') or
                                     getattr(current_app.view_functions[request.endpoint], 'is_public', False)) or \
                    current_user.is_authenticated:
                return
            else:
                return redirect(url_for('auth.login'))

        self.app.logger.info('Flask-Login - Session management initialized')

        principals = Principal(self.app)

        self.app.logger.info('Flask-Principal - Access management initialized')

        @identity_loaded.connect_via(self.app)
        def on_identity_loaded(sender, identity):
            """
            Loading the identity for the current_user, to allow and restrict resources.
            :return:
            """
            # Identity felhasználó beállítása
            from flask_login import current_user
            import app
            identity.user = current_user

            def has_equipment_permission(equipment_id):
                return identity.can(EquipmentPermission(str(equipment_id)))

            def has_role(role):
                return identity.can(Permission(RoleNeed(role)))

            identity.user.has_role = has_role
            identity.user.has_equipment_permission = has_equipment_permission

            # UserNeed az identitinek
            if hasattr(current_user, 'id'):
                from flask_principal import UserNeed
                identity.provides.add(UserNeed(current_user.id))

                # Eszköz szintű jogosultságok frissítése
                from app import EquipmentPermission
                from app.models import User, Role
                from app.models import db_session

                # for right in db_session.query(Role).join('equipment_roles').join('users').filter(*[
                #     User.id == current_user.id
                # ]):

                for role in current_user.roles:
                    for right in role.equipment_roles:
                        identity.provides.add(app.EquipmentViewNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentCreateNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentModifyNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentDeleteNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentRunNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentExportNeed(str(right.equipment_id)))
                        identity.provides.add(app.EquipmentScheduleNeed(str(right.equipment_id)))

                        permissions = ",".join(str(p) for p in identity.provides)
                        auth_logger.debug('Permissions of %s: %s' % (current_user.username, permissions))

            # Szerepkörök frissítése adatbázisból
            if hasattr(current_user, 'roles'):
                from flask_principal import RoleNeed

                for role in current_user.roles:
                    identity.provides.add(RoleNeed(role.name))

                    if 'administrator' == role.name:
                        identity.provides.add(app.AllRunNeed())
                        identity.provides.add(app.AllScheduleNeed())
                    if 'administrator' == role.name or 'operator' == role.name:
                        identity.provides.add(app.AllViewNeed())
                        identity.provides.add(app.AllExportNeed())
                        identity.provides.add(app.AllCreateNeed())
                        identity.provides.add(app.AllModifyNeed())
                        identity.provides.add(app.AllDeleteNeed())

    def initial_logging(self):
        """
        Formatting and coloring the Console output
        :return:
        """
        coloredlogs.install(
            logger=self.app.logger,
            fmt='[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s',
            level=logging.INFO
        )

    def setup_error_log(self):
        """
        Setup error log file.
        :return:
        """
        error_log_file_handler = logging.FileHandler('%s/error.log' % self.app.config['LOG_FOLDER'])
        error_log_file_handler.setLevel(level=logging.ERROR)
        formatter = logging.Formatter(
            '[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s')
        error_log_file_handler.setFormatter(formatter)
        self.app.logger.addHandler(error_log_file_handler)

    def setup_scheduler_log(self):
        """
        Setup a log file for scheduler.
        :return:
        """
        schedule_logger = logging.getLogger('scheduler')
        schedule_logger.setLevel(level=self.app.config['LOGGING_LEVEL'])
        logging.getLogger('apscheduler').setLevel(self.app.config['LOGGING_LEVEL'])

        schedule_log_file_handler = logging.FileHandler('%s/scheduler.log' % self.app.config['LOG_FOLDER'])
        schedule_log_file_handler.setLevel(level=self.app.config['LOGGING_LEVEL'])
        formatter = logging.Formatter(
            '[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s')
        schedule_log_file_handler.setFormatter(formatter)

        schedule_logger.addHandler(schedule_log_file_handler)

        self.app.logger.addHandler(schedule_log_file_handler)

    def setup_application_logging(self):

        # Single-shot loggolás esetán töröljük az előzőleg elkészült log fileokat.
        if self.app.config['LOGGING_SINGLE_SHOT']:
            files = glob.glob('%s/*' % self.app.config['LOG_FOLDER'])
            for f in files:
                try:
                    os.remove(f)
                except PermissionError as e:
                    self.app.logger.warning(str(e))

        file_handler = logging.FileHandler('logs/output.log')
        file_handler.setLevel(level=self.app.config['LOGGING_LEVEL'])
        self.app.logger.setLevel(level=self.app.config['LOGGING_LEVEL'])
        self.app.logger.addHandler(file_handler)

        # fmeter_logger = logging.getLogger('fmeter')
        # fmeter_logger.setLevel(logging.DEBUG)
        # flask_app.logger.addHandler(fmeter_logger)
        # SQL Alchemy logger add to logging
        engine_io_logger = logging.getLogger('engineio')
        engine_io_logger.setLevel(logging.WARNING)
        self.app.logger.addHandler(engine_io_logger)

        socket_io_logger = logging.getLogger('socketio')
        socket_io_logger.setLevel(logging.WARNING)
        self.app.logger.addHandler(engine_io_logger)

        coloredlogs.set_level(level=self.app.config['LOGGING_LEVEL'])

    def setup_configuration(self, **kwargs):
        """
        Konfiguráció beállítása
        :param kwargs: Paraméter kulcs-érték párok
        :return:
        """
        try:
            self.environment = kwargs['environment']
            self.app.logger.info('Environment set to %s' % self.environment)
            current_configuration_name = 'config.%sConfig' % self.environment.title()
            self.app.config.from_object(current_configuration_name)
            self.app.logger.info('Setup %s configuration variables' % self.environment)
            for configuration_key in sorted(self.app.config.keys()):
                self.app.logger.info('%s = %s' % (configuration_key, self.app.config[configuration_key]))
        except BaseException as ex:
            self.app.logger.exception("message")
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='%s environment not exists.' % self.environment)

    def override_configuration_from_startup_parameters(self, **kwargs):
        """
        Konfiguráció felülírása indítási paraméterekkel
        :param kwargs: Indítási paraméterek kulcs-érték párjai.
        :return:
        """
        try:
            for startup_parameter in sorted(kwargs.keys()):
                # Csak a valid paramétereket írjuk felül
                if kwargs[startup_parameter] is not None:
                    # A paramétert átkonvertáljuk környezeti változóvá a konfigurációhoz
                    configuration_key = self._convert_underscore_to_camelcase(startup_parameter)
                    # Beállítjuk a Flask configurációban
                    self.app.config[configuration_key] = kwargs[startup_parameter]
                    self.app.logger.warning('%s = %s' % (configuration_key, kwargs[startup_parameter]))

                if startup_parameter == 'db_name' and kwargs[startup_parameter] != "NOT_SET":
                    self.apply(database_name=kwargs[startup_parameter])

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Startup parameters initialization failed.')

    def apply(self, database_name):
        self.app.config.update(SQLALCHEMY_DATABASE_URI='postgresql://fmeter:qwe123@localhost/' + database_name)
        self.app.logger.warning('FMeter configuration changed to database %s' % database_name)

    @staticmethod
    def _convert_underscore_to_camelcase(word):
        """
        A xx-xxx-xx forméban megadot sztringet XX_XXX_XX formájúvá konvertálja.
        :return: Körnxezeti változóként elfogadható token
        """
        return ''.join(x.upper() or '-' for x in word.split('-'))

    def init_persistence(self):
        """
        Adatbáziskezelő szervíz elindítása
        :return:
        """
        try:
            self.app.logger.info('Connect to database: %s' % self.app.config['SQLALCHEMY_DATABASE_URI'])
            db = SQLAlchemy(app=self.app)
            self.app.extensions['db'] = db
            self.register_service('db', db)

            db_session = DbHandlerService(app=self.app)
            self.register_service('db_session', db_session)
        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Database initialization failed.')

    def init_workstation(self, workstation):
        """
        Állomásvezérlő felállítása, és kapcsolása az adatbázishoz
        :param workstation: Állomásvezérlő neve (slug)
        :return:
        """
        pass

    def instantiate_resource_manager(self):
        """
        Resource manager instantiation and exception handling for the VISA subsystem.
        :param backend:
        :return:
        """
        try:
            import importlib
            ResourceManagerClass = getattr(
                importlib.import_module(self.app.config['RESOURCE_MANAGER']),
                "ResourceManager"
            )

            visa_backend = self.app.config['VISA_BACKEND']
            rm = ResourceManagerClass(visa_backend)

            if self.app.config['RESOURCE_MANAGER'] == 'eth_gpib':
                rm.gpib_virtual_pipe(
                    first_card_addr=self.app.config['ETH_GPIB2_HOST'],
                    first_card_port=self.app.config['ETH_GPIB2_PORT'],
                    second_card_addr=self.app.config['ETH_GPIB1_HOST'],
                    second_card_port=self.app.config['ETH_GPIB1_PORT'],
                    usb_card_port1=self.app.config['USB_GPIB_PORT1'],
                    usb_card_port2=self.app.config['USB_GPIB_PORT2']
                )
                logging.warning('ETH-GPIB2: %s:%s' % (self.app.config['ETH_GPIB2_HOST'], self.app.config['ETH_GPIB2_PORT']))
                logging.warning('ETH-GPIB1: %s:%s' % (self.app.config['ETH_GPIB1_HOST'], self.app.config['ETH_GPIB1_PORT']))

            self.register_service('rm', rm)
            logging.warning(f"Instantiated {ResourceManagerClass} resource manager with backend: {visa_backend}")
        except OSError as e:
            raise ApplicationException(e, f"Could not initialize VISA backend[{ visa_backend }]!")
        return rm

    def register_service(self, name, service):
        self.app.logger.info("registering service with name: %s" % name)
        if isinstance(service, object):
            self.service_instances[name] = service
            self.services[name] = service.__class__
        else:
            self.services[name] = service

    def service(self, name):
        try:

            if name not in self.service_instances:
                self.service_instances[name] = self.services[name]()

            return self.service_instances[name]
        except BaseException as e:

            self.app.logger.error(str(e))
            raise ApplicationException(cause=e, message='Missing services, please check your installation.')

    def service_decorator(self, name, **options):

        def decorator(f):
            self.app.logger.warning('Register measurement class %s' % str())
            if 'slug' in options:
                self.register_service(name, f(name=options['slug']))
            else:
                self.register_service(name, f())
            return f

        return decorator

    def startup_parameter_validation(self, kwargs):
        pass

    def shutdown(self):
        self.app.logger.info('Manual shutdown')
        from app.models import db_session
        db_session.close_all()


class Server(Kernel, Command):
    socketio = None
    db_session = None
    is_working = None
    system_clock = None
    help = description = 'Run FMeter server.'

    option_list = (
        Option('--env', '-e',
               dest='environment',
               required=True,
               choices=[
                   'development',
                   'staging',
                   'deployment',
                   'production'
               ],
               help="Set the environment, could be 'development' or 'staging' or 'deployment' or 'production'"),
        Option('--que', '-q',
               dest='max_que_id',
               default='5',
               choices=[
                   '1',
                   '2',
                   '3',
                   '4',
                   '5',
                   '6',
                   '7',
                   '8',
                   '9',
                   '10'
               ],
               help="Set the environment, could be 'development' or 'staging' or 'deployment' or 'production'"),
        Option('--workstation', '-w',
               dest='workstation',
               default='hun_tarnok_khrh',
               help="Set the current workstation, by slug, default=hun_tarnok_khrh"),
        Option('--disable-measure', dest='disable_measure', action='store_true', help="Disable measurement"),
        Option(
            '--disable-db-backup',
            dest='disable_db_backup',
            action='store_true',
            help="Disable <DbBackup>"
        ),
        Option(
            '--disable-is-working',
            dest='disable_is_working',
            action='store_true',
            help="Disable <IsWorking>"
        ),
        Option('--disable-scheduler', dest='disable_scheduler', action='store_true', help="Disable schedule"),
        Option('--disable-ui-edit', dest='disable_ui_edit', action='store_true', help="Disable user-interface"),
        Option('--show-all-measurement', '-a',
               dest='show_all_measurement',
               default=False,
               help="Switch equipment filtering by workstation"),
        Option('--db-name', '-d',
               dest='db_name',
               default='NOT_SET',
               help="Set the currently used database, default=fmeter_dev"),
        Option('--port', '-p',
               dest='port',
               default=5000,
               help="Port of the HTTP server"),
        Option('--visa-backend', '-b',
               dest='visa_backend',
               help="Set VISA backend (@py|@ni|<simulation-file-name.yaml>@sim)"),
        Option('--logging-level', '-l',
               dest='logging_level',
               default='WARNING',
               help="Set logging level, could be 'DEBUG': when display data and tracing, 'INFO': when display only the activities of the system, 'WARNING': when resource reservation and not usual operation, 'ERROR': when only display exceptions and malfunctions"),
        Option('--socket-host', '-s',
               dest='socket_host',
               default='0.0.0.0',
               help="Hostname or IP address of the socket server, default=localhost/0.0.0.0"),
        Option('--eth-gpib2-host', '-eh2',
               dest='eth_gpib2_host',
               help="Hostname or IP address of the ETH-GPIB2 converter"),
        Option('--eth-gpib2-port', '-ep2',
               dest='eth_gpib2_port',
               help="Port of the ETH-GPIB2 converter"),
        Option('--eth-gpib1-host', '-eh1',
               dest='eth_gpib1_host',
               help="Hostname or IP address of the ETH-GPIB1 converter"),
        Option('--eth-gpib1-port', '-ep1',
               dest='eth_gpib1_port',
               help="Port of the ETH-GPIB1 converter"),
        Option('--resource-manager', '-rm',
               dest='resource_manager',
               help="Resource manager namespace",
               choices=[
                   'visa',
                   'eth_gpib'
               ]),
    )

    def run(self, **kwargs):
        """
        Main entry point of kernel
        :param db_name: Startup parameter, select the database which the system connected (only active in env=dynamicdb)
        :param environment: Startup parameter of system running mode
        :param workstation: Startup parameter, which identifies the host of the system.
        :return:
        """

        super().run(**kwargs)

        self.log_event(message='Application started')

        self.instantiate_resource_manager()

        # from app.extensions import login_manager
        # login_manager.init_app(self.app)
        self.app.logger.info('Initialize socket communication')
        self.init_socket_communication()

        self.app.logger.info('Importing measure services')
        self.import_measurement_services()

        self.app.logger.info('Registering blueprints')
        self.register_blueprints()

        self.app.logger.info('Registering Error views')
        register_error_views(self.app)

        self.app.logger.info('Initialize middlewares')
        self.register_middlewares()

        """
        Handling DISABLED modules based on config
        """
        if not self.app.config['DISABLE_MEASURE']:
            self.app.logger.info('Initialize queues')
            self.init_queues()
        else:
            self.app.logger.warning('Measurement is DISABLED, none of the measurement functionality working')

        if not self.app.config['DISABLE_SCHEDULER']:
            # To avoid duplicated APScheduler
            if not self.app.debug or not self.app.config['USE_RELOADER'] or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
                self.app.logger.info('Running APScheduler... ')
                self.run_scheduler()
        else:
            self.app.logger.warning('Scheduler is DISABLED, none of the schedule functionality working')

        if self.app.config['DISABLE_UI_EDIT']:
            self.app.logger.warning('User-interface edit mode is disabled, none of the edit functionality working')
        else:
            self.app.logger.info('User-interface edit mode is enabled')

        # Create service instances:
        self.init_services()

        if not self.app.config['DISABLE_SCHEDULER']:
            self.resume_all_schedules()

        def signal_handler(signal, frame):
            import app
            kernel = app.kernel()
            kernel.shutdown()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        # TODO: rá kell nézni, miért nincs a SIKILL benne
        # signal.signal(signal.SIGKILL, signal_term_handler)

        self.app.logger.info('Running sockets...')

        self.print_startup_info()

        self.socketio.run(
            self.app,
            host=self.app.config['SOCKET_HOST'],
            port=self.app.config['PORT'],
            use_reloader=self.app.config['USE_RELOADER']
        )

    @property
    def current_workstation(self):
        if self.workstation is None:
            from app.models import Workstation, db_session
            self.workstation = db_session.query(Workstation).filter_by(slug=self.workstation_slug).first()
        return self.workstation

    def init_workstation(self, workstation):
        """
        Állomásvezérlő felállítása, és kapcsolása az adatbázishoz
        :param workstation: Állomásvezérlő neve (slug)
        :return:
        """
        try:

            from app.models import Workstation, db_session

            self.app.logger.info('Set workstation: %s' % workstation)
            self.workstation_slug = workstation

            self.workstation = db_session.query(Workstation).filter_by(slug=workstation).one_or_none()

            if self.workstation is None:
                raise ApplicationException(message='No workstation found with name "%s"' % workstation)

        except BaseException as ex:
            self.app.logger.error(str(ex))
            traceback.print_exc()
            raise ApplicationException(cause=ex, message='Workstation initialization failed')

    def startup_parameter_validation(self, kwargs):
        if 'workstation' not in kwargs.keys():
            raise ApplicationException(message='Parameter "workstation" is missing')
        elif 'environment' not in kwargs.keys():
            raise ApplicationException(message='Parameter "env" is missing')
        else:
            current_app.logger.warning("Run %s[env=%s, workstation=%s]" % (
                str(self.__class__.__name__), kwargs['environment'], kwargs['workstation']))

    def init_socket_communication(self):
        try:
            # self.socketio = SocketIO(async_mode="threading")
            self.socketio = SocketIO(app=self.app)
            self.app.logger.info(f"Connect sockets to host { self.app.config['SOCKET_HOST'] }")
            self.register_service('socketio', self.socketio)
        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='SocketIO communication initialization failed')

    def init_queues(self):
        try:
            from app.models import Workstation, db_session
            from app.queue_handler import QueueHandler

            """ Creating instances of QueueHandler, one per queue. """
            for queue_id in self.workstation.queue_ids:
                queue_handler = QueueHandler(
                    socketio=self.socketio,
                    que_id=queue_id
                )

                self.register_service(f"queue_handler_{queue_id}", queue_handler)

        except BaseException as ex:
            traceback.print_exc()
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Measurement queues initialization failed')

    def init_services(self):
        if not self.app.config['DISABLE_IS_WORKING']:
            is_working_service = IsWorkingService(app=self.app)
            self.app.logger.info('Initialized IsWorking')
            self.register_service(
                name=str(is_working_service),
                service=is_working_service
            )
        else:
            self.app.logger.warning('IsWorking is DISABLED')

        system_clock_service = SystemClockService(app=self.app)
        self.app.logger.info('Initialized SystemClock')
        self.register_service(
            name=str(system_clock_service),
            service=system_clock_service
        )

        if not self.app.config['DISABLE_DB_BACKUP']:
            backup_service = BackupService(app=self.app)
            self.app.logger.info('Initialized BackupService')
            self.register_service(
                name=str(backup_service),
                service=backup_service
            )

        cleanup_service = CleanupService(app=self.app)
        self.app.logger.info('Initialized CleanupService')
        self.register_service(
            name=str(cleanup_service),
            service=cleanup_service
        )

        auto_export_service = AutoExportService(app=self.app)
        self.app.logger.info('Initialized AutoExportService')
        self.register_service(
            name=str(auto_export_service),
            service=auto_export_service
        )

    def run_scheduler(self):
        try:
            db = self.service('db')  # type: SQLAlchemy

            # Scheduler configuration
            scheduler = BackgroundScheduler(
                jobstores=dict(
                    default=SQLAlchemyJobStore(engine=db.engine, tablename='scheduled_jobs')
                ),
                executors=dict(
                    default=ThreadPoolExecutor(20),
                    processpool=ProcessPoolExecutor(20)
                ),
                job_defaults=dict(
                    coalesce=False,
                    max_instances=1
                ),
                timezone=utc
            )

            scheduler.start()

            self.register_service('scheduler', scheduler)
        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Scheduler initialization failed')

    def resume_all_schedules(self):
        """
        Resume all automatic schedules on all queues at startup, then store state
        in QueueHandler instances.

        # TODO: Queue DB modell felvétele után nem szükséges
        :return:
        """
        from app.service_requests import toggle_automatic_jobs_in_queue

        for queue_id in self.workstation.queue_ids:
            toggle_automatic_jobs_in_queue(queue_id=queue_id, cmd='resume')

        self.app.logger.info('All automatic jobs are resumed')

    def register_blueprints(self):
        import matplotlib
        matplotlib.use('Agg')
        current_app.logger.info("Set Matplotlib backend: %s" % matplotlib.get_backend())

        current_app.logger.info("Registering blueprints ...")
        from app.controllers.workstation_settings.antenna import blueprint as ws_antenna_blueprint
        from app.controllers.workstation_settings.globalvar import blueprint as ws_globals_blueprint
        from app.controllers.workstation_settings.equipment import blueprint as ws_equipment_blueprint
        from app.controllers.workstation_settings.user import blueprint as ws_user_blueprint
        from app.controllers.measurements.measurements import blueprint as measurements_blueprint
        from app.controllers.home import blueprint as home_blueprint
        from app.controllers.auth import blueprint as auth_blueprint
        from app.controllers.schedule import blueprint as schedule_blueprint
        from app.controllers.services import blueprint as services_blueprint
        from app.controllers.data import blueprint as data_blueprint
        from app.controllers.eventlog import blueprint as eventlog_blueprint
        from app.controllers.map_tiles import blueprint as map_tiles_blueprint

        blueprints = [
            measurements_blueprint,
            ws_antenna_blueprint,
            ws_globals_blueprint,
            ws_equipment_blueprint,
            map_tiles_blueprint,
            home_blueprint,
            schedule_blueprint,
            services_blueprint,
            data_blueprint,
            eventlog_blueprint,
            auth_blueprint,
            ws_user_blueprint
        ]

        for blueprint in blueprints:
            self.app.register_blueprint(blueprint)

    @staticmethod
    def import_measurement_services():
        # FIXME: MeasureService registration
        # I know this looks weird...
        # These imports are necessary for MeasureServices to register, ! DO NOT DELETE !
        from app.measurements.narda import MeasureServiceNarda
        from app.measurements.gps_request import MeasureServiceGPSRequest
        from app.measurements.adam_relay import MeasureServiceAdamRELAY
        from app.measurements.antenna_rotator import MeasureServiceAntennaROTATOR
        from app.measurements.duodem import MeasureServiceDuodem
        from app.measurements.sat_tandberg import MeasureServiceSATTandberg
        from app.measurements.esmb_urh import MeasureServiceEsmbURH
        from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB
        from app.measurements.esmb_fft_frequency_corr import MeasureServiceESMBFFTfrequencycorrection
        from app.measurements.field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT
        from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB
        from app.measurements.field_strength_ek import MeasureServiceFieldStrengthEK
        from app.measurements.field_strength_ek import MeasureServiceFieldStrengthEK
        from app.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
        from app.measurements.fft_frequency_corr import MeasureServiceFFTfrequencycorrection
        from app.measurements.esmb_urh import MeasureServiceEsmbURH
        from app.measurements.urh_demoduation import MeasureServiceURHDemodulation
        from app.measurements.adam_relay import MeasureServiceAdamRELAY
        from app.measurements.miki_selector import MeasureServiceMikiSELECTOR
        from app.measurements.urh_band_measure_hp import MeasureURHBandMeasureServiceHP
        from app.measurements.occupancy_hp import MeasureServiceOccupancyHP
        from app.measurements.sat_tandberg import MeasureServiceSATTandberg
        from app.measurements.urh_band_measure_hp_tandberg import MeasureURHBandMeasureServiceHPTandberg
        from app.measurements.field_strength_ek import MeasureServiceFieldStrengthEK
        from app.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
        from app.measurements.field_strength_hp import MeasureServiceFieldStrengthHP
        from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB
        from app.measurements.field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT

        # These imports are necessary for MeasureForms to register, ! DO NOT DELETE !
        from app.forms.measurements.urh_demodulation import URHDemodulationForm
        from app.forms.measurements.adam_relay import AdamRELAYForm
        from app.forms.measurements.antenna_rotator import AntennaROTATORForm
        from app.forms.measurements.duodem import DuodemForm
        from app.forms.measurements.esmb_fft_frequency_corr import FieldStrengthESMBFFTCorrForm
        from app.forms.measurements.esmb_urh import EsmbURHForm
        from app.forms.measurements.fft_frequency_corr import FftFrequencyCorrForm
        from app.forms.measurements.field_strength_ek import FieldStrengthEKForm
        from app.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
        from app.forms.measurements.field_strength_esmb_fft import FieldStrengthESMBFFTForm
        from app.forms.measurements.field_strength_hp import FieldStrengthHPForm
        from app.forms.measurements.frequency_ek_fft import FrequencyEKFFTForm
        from app.forms.measurements.gps_request import GPSRequestForm
        from app.forms.measurements.miki_selector import MikiSELECTORForm
        from app.forms.measurements.narda import NardaForm
        from app.forms.measurements.occupancy_hp import OccupancyHPForm
        from app.forms.measurements.sat_tandberg import SATTandbergForm
        from app.forms.measurements.urh_band_measure_hp import URHBandMeasureHPForm
        from app.forms.measurements.urh_band_measure_hp_tandberg import URHBandMeasureHPTandbergForm
        from app.forms.measurements.urh_demodulation import URHDemodulationForm

    def register_middlewares(self):
        self.app.logger.info("Registering the middlewares")
        self.app.wsgi_app = MethodMiddleware(self.app.wsgi_app)

        """
        Serving static files directly
        """
        self.app.wsgi_app = StaticMiddleware(self.app.wsgi_app,
                                             static_root='static',
                                             static_dirs=[os.path.join(os.path.dirname(__name__), 'app/static')])

        """
        Debug Tool for SQL Query-s ( localhost:5000/__sqltap__ )
            
            docs: https://github.com/inconshreveable/sqltap
        
        """
        self.app.wsgi_app = SQLTapMiddleware(self.app.wsgi_app)

    def print_startup_info(self):
        import git
        repo = git.Repo()
        print("""
            ==================================================================================
                _________  ___     _            
                |  ___|  \/  |    | |           
                | |_  | .  . | ___| |_ ___ _ __ 
                |  _| | |\/| |/ _ \ __/ _ \ '__|
                | |   | |  | |  __/ ||  __/ |   
                \_|   \_|  |_/\___|\__\___|_|   

                Verzió: {}
                Branch: {}
                Commit: {}
        {}
            =================================================================================
            """.format(
            __import__('app').__version__,
            repo.active_branch.name,
            repo.head.object.hexsha[:7],
            "\n".join(["\t\t" + row for row in repo.head.object.message.strip().split("\n")])
        ))

        print("Started services:\n")
        for key, value in self.service_instances.items():
            print("\t%s[ %s ]" % (str(key).ljust(35), str(value)))

    def shutdown(self):
        try:
            self.log_event(message='Application ended')
            self.app.logger.warning('Application shut down')

            if not self.app.config['DISABLE_SCHEDULER']:
                scheduler = self.service('scheduler')
                scheduler.shutdown()

            super().shutdown()

            self.socketio.stop()
        except BaseException as e:
            self.app.logger.error(e)


class FmeterShell(FlaskShell, Kernel):
    help = description = 'Runs a Python shell inside Flask application context, without IPython and BPython.'

    option_list = Kernel.option_list

    def __init__(self, app, kernel_registry, banner=None, make_context=None, use_ipython=True, use_bpython=True):
        FmeterShell.__bases__[1].__init__(self, app, kernel_registry)
        FmeterShell.__bases__[0].__init__(self, banner, make_context, use_ipython, use_bpython)

    def run(self, **kwargs):
        """
        Main entry point of shell
        :param db_name: Startup parameter, select the database which the system connected (only active in env=dynamicdb)
        :param environment: Startup parameter of system running mode
        :param workstation: Startup parameter, which identifies the host of the system.
        :param no_ipython: Startup parameter, flag to enable IPython
        :param no_bpython: Startup parameter, flag to enable BPython
        :return:
        """
        current_app.logger.warning("Run shell ...")
        FmeterShell.__bases__[1].run(self, **kwargs)
        FmeterShell.__bases__[0].run(
            self,
            self.app.config['NO_IPYTHON'],
            self.app.config['NO_BPYTHON'],
            self.app.config['NO_PTIPYTHON'],
            self.app.config['NO_PTPYTHON']
        )


class KernelRegistry:
    commands = {}
    current_kernel = None

    def set_current_kernel(self, _kernel):
        self.current_kernel = _kernel

    def get_current_kernel(self) -> Kernel:
        return self.current_kernel
