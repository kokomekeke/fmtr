import glob
import pickle
import logging
import signal
import sys
import os
import traceback
import coloredlogs

from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.util import obj_to_ref
from sqlalchemy import select
from sqltap.wsgi import SQLTapMiddleware
from flask_babel import Babel
from flask_login import current_user
from flask_script import Command
from flask_script import Shell as FlaskShell
from flask_script import Option
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
from pytz import utc
from flask import (
    current_app,
    session,
    redirect,
    url_for,
    request,
    abort
)
from http import HTTPStatus

from fmeter.middlewares import StaticMiddleware
from fmeter.common import LoggableMixin
from fmeter.exceptions import ApplicationException
from fmeter.middlewares import MethodMiddleware
from fmeter.controllers.error import register_error_views

from fmeter.services import (
    IsWorking,
    DbCleanup,
    SystemClock,
    DbHandler,
    HostDiagnostics,
    Export,
    DbReplication
)


class Kernel(Command, LoggableMixin):
    app = None
    kernel_registry = None
    services = {}
    service_instances = {}
    environment = None
    workstation = None
    workstation_slug = None
    visa_backend = None

    def __init__(self, app, kernel_registry):

        self.app = app
        self.kernel_registry = kernel_registry
        self.kernel_registry.set_current_kernel(self)

        super().__init__()

    @property
    def log_path(self) -> str:
        """
        Creates the log folder path if not exists
        :return: log folder path
        """
        path = f"{self.app.config.get('LOG_FOLDER')}/{self.workstation_slug}"

        if not os.path.exists(path):
            os.makedirs(path)

        return path

    def create_logger(self, level=logging.DEBUG) -> logging.Logger:
        return self.app.logger

    def run(self, **kwargs):

        self.initial_logging()

        self.startup_parameter_validation(kwargs)

        # Konfiguráció beállítása a config.py-ból
        self.app.logger.info("Initialize configuration variables")
        self.setup_configuration(**kwargs)

        # Indítási paraméterek leképezése és beállítása
        self.app.logger.info("Override configuration variables from startup parameters")
        self.override_configuration_from_startup_parameters(**kwargs)

        if 'workstation' in kwargs:
            self.workstation_slug = kwargs['workstation']

        # Adatbázis szervíz inicializálása
        self.app.logger.info("Initialize database")
        self.init_persistence()

        if 'workstation' in kwargs:
            # Állomásvezérlő beállítás
            self.app.logger.info("Initialize workstation")
            self.init_workstation(workstation=self.workstation_slug)

        self.setup_application_logging()
        self.initialize_access_protection()
        self.setup_error_log()
        self.setup_scheduler_log()

    def initialize_access_protection(self):
        from flask_login import LoginManager
        from flask_principal import (
            Principal,
            Permission,
            identity_loaded
        )

        # Flask-Login modul inicializálása
        login_manager = LoginManager(app=self.app)
        login_manager.login_view = 'auth.login'

        # Principal(fmeter)
        auth_logger = self.app.logger

        # Felhasználók betöltése az adatbázisból
        @login_manager.user_loader
        def load_user(user_id):
            from fmeter.models import db_session
            from fmeter.models import User
            return db_session.query(User).get(user_id)

        # # API kulcs alapján fejlécből is beállítható authentikációs token.
        # @login_manager.request_loader
        # def load_user_from_request(request):
        #     from fmeter.models import db_session
        #     from fmeter.models import User
        #
        #     # Először megpróbálunk api_key alapján url argból bejelentkezni
        #     api_key = request.args.get('api_key')
        #     if api_key:
        #         user = db_session.query(User).filter_by(api_key=api_key).first()
        #         if user:
        #             return user
        #
        #     # Ha nem iskerült, akkor megpróbáljuk HTTP authorizációs fejléc alapján
        #     api_key = request.headers.get('Authorization')
        #     if api_key:
        #         api_key = api_key.replace('Basic ', '', 1)
        #         try:
        #             api_key = base64.b64decode(api_key)
        #         except TypeError:
        #             pass
        #         user = db_session.query(User).filter_by(api_key=api_key).first()
        #         if user:
        #             return user
        #
        #     # None, ha minden erőfeszítésünket bukás kísérte
        #     return None

        @self.app.before_first_request
        def force_logout_users():
            """
            Dropping users after server reload
            disabled in development environments due to frequent restart
            :return:
            """
            from fmeter.models import db_session
            from fmeter.models import User

            force_logout_disabled = [
                "STAGING",
                "DEVELOPMENT"
            ]

            if current_app.config['NAME'] not in force_logout_disabled:
                from fmeter.service_requests import new_event_log
                from fmeter.models import EventType
                session.clear()

                for row in db_session.query(User):
                    if row.authenticated:
                        new_event_log(
                            message=f"Szerver újraindítás során { row.username } felhasználó automatikusan kiléptetve.",
                            type=EventType.USER_LOGGED_OUT
                        )
                    row.authenticated = False
                db_session.commit()
                current_app.logger.info("Users logged out...")

        @self.app.before_request
        def check_route_access():
            """
            Checking for auth on every request
            Routes can be whitelisted with @public_route decorator ( fmeter.utils )
            :return: Unauthorized access is redirected to login page
            """
            if request.endpoint and (request.endpoint.startswith('static') or
                                     getattr(current_app.view_functions[request.endpoint], 'is_public', False)) or \
                    current_user.is_authenticated:
                return
            else:
                if request.is_xhr:
                    print("ABORTING REQUEST")
                    abort(HTTPStatus.UNAUTHORIZED)

                return redirect(url_for('auth.login'))

        self.app.logger.info("Flask-Login - Session management initialized")

        Principal(self.app)
        self.app.logger.info("Flask-Principal - Access management initialized")

        @identity_loaded.connect_via(self.app)
        def on_identity_loaded(sender, identity):
            """
            Loading the identity for the current_user, to allow and restrict resources.
            :return:
            """
            # Identity felhasználó beállítása
            from flask_login import current_user
            import fmeter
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
                from fmeter import EquipmentPermission
                from fmeter.models import User, Role
                from fmeter.models import db_session

                # for right in db_session.query(Role).join('equipment_roles').join('users').filter(*[
                #     User.id == current_user.id
                # ]):

                for role in current_user.roles:
                    for right in role.equipment_roles:
                        identity.provides.add(fmeter.EquipmentViewNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentCreateNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentModifyNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentDeleteNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentRunNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentExportNeed(str(right.equipment_id)))
                        identity.provides.add(fmeter.EquipmentScheduleNeed(str(right.equipment_id)))

                        permissions = ",".join(str(p) for p in identity.provides)
                        auth_logger.debug('Permissions of %s: %s' % (current_user.username, permissions))

            # Szerepkörök frissítése adatbázisból
            if hasattr(current_user, 'roles'):
                from flask_principal import RoleNeed

                for role in current_user.roles:
                    identity.provides.add(RoleNeed(role.name))

                    if 'administrator' == role.name:
                        identity.provides.add(fmeter.AllRunNeed())
                        identity.provides.add(fmeter.AllScheduleNeed())
                    if 'administrator' == role.name or 'operator' == role.name:
                        identity.provides.add(fmeter.AllViewNeed())
                        identity.provides.add(fmeter.AllExportNeed())
                        identity.provides.add(fmeter.AllCreateNeed())
                        identity.provides.add(fmeter.AllModifyNeed())
                        identity.provides.add(fmeter.AllDeleteNeed())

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
        error_log_file_handler = logging.FileHandler(f"{self.log_path}/error.log")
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

        schedule_log_file_handler = logging.FileHandler(f"{self.log_path}/scheduler.log")
        schedule_log_file_handler.setLevel(level=self.app.config['LOGGING_LEVEL'])
        formatter = logging.Formatter(
            '[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s')
        schedule_log_file_handler.setFormatter(formatter)

        schedule_logger.addHandler(schedule_log_file_handler)

        self.app.logger.addHandler(schedule_log_file_handler)

    def setup_application_logging(self):

        # Single-shot loggolás esetán töröljük az előzőleg elkészült log fileokat.
        if self.app.config['LOGGING_SINGLE_SHOT']:
            files = glob.glob(f"{self.log_path}/*")
            for f in files:
                try:
                    os.remove(f)
                except PermissionError as e:
                    self.app.logger.warning(str(e))

        file_handler = logging.FileHandler(f"{self.log_path}/output.log")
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
            self.app.logger.info(f"Environment set to {self.environment}")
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
        Override configuration with startup parameters
        :param kwargs: Startup parameter key-value pairs
        :return:
        """
        try:
            for param_key in sorted(kwargs.keys()):
                param = kwargs[param_key]

                # Only override the valid parameters
                if param is not None:
                    # Convert parameter to env var for config
                    configuration_key = self._convert_underscore_to_camelcase(param_key)

                    # Set the override in Flask config
                    self.app.config[configuration_key] = param
                    self.app.logger.warning(f"{configuration_key} = {param}")

                if param_key == 'db_name' and param != "NOT_SET":
                    db_uri_full = f"'postgresql://fmeter:qwe123@localhost'/{param}"
                    self.app.config.update(SQLALCHEMY_DATABASE_URI=db_uri_full)
                    self.app.logger.warning(
                        f"Configuration overridden to database {param}"
                    )

                if param_key == 'db_uri':
                    self.app.config.update(SQLALCHEMY_DATABASE_URI=f"{param}/{self.app.config['DB_NAME']}")
                    self.app.logger.warning(f"Override db_uri {param}")

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Startup parameters initialization failed.')

    @staticmethod
    def _convert_underscore_to_camelcase(word):
        """
        A xx-xxx-xx forméban megadot sztringet XX_XXX_XX formájúvá konvertálja.
        :return: Körnxezeti változóként elfogadható token
        """
        return ''.join(x.upper() or '-' for x in word.split('-'))

    def init_persistence(self):
        """
        Initiate Database connection with ORM, create Session handling DbHandler instance
        """
        try:
            self.app.logger.info(f"Connect to database: {self.app.config['SQLALCHEMY_DATABASE_URI']}")

            db = SQLAlchemy(app=self.app)
            self.app.extensions['db'] = db
            self.register_service('db', db)

            db_session = DbHandler(app=self.app)
            self.app.extensions['db_handler'] = db_session
            self.register_service('db_session', db_session)

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message="Database initialization failed.")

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
                logging.warning(f"ETH-GPIB2: {self.app.config['ETH_GPIB2_HOST']}:{self.app.config['ETH_GPIB2_PORT']}")
                logging.warning(f"ETH-GPIB1: {self.app.config['ETH_GPIB1_HOST']}:{self.app.config['ETH_GPIB1_PORT']}")

            self.register_service('rm', rm)
            logging.warning(f"Instantiated {ResourceManagerClass} resource manager with backend: {visa_backend}")
        except OSError as e:
            raise ApplicationException(e, f"Could not initialize VISA backend[{visa_backend}]!")
        return rm

    def register_service(self, name: str, service):
        self.app.logger.info(f"Registered KernelService services['{name}']")
        if isinstance(service, object):
            self.service_instances[name] = service
            self.services[name] = service.__class__
        else:
            self.services[name] = service

    def service(self, name: str):
        try:

            if name not in self.service_instances:
                self.service_instances[name] = self.services[name]()

            return self.service_instances[name]

        except BaseException as e:
            self.app.logger.error(str(e))
            raise ApplicationException(
                 cause=e,
                 message="Missing services, please check your installation."
            )

    def is_service_enabled(self, name: str) -> bool:
        return name in self.service_instances

    def service_decorator(self, name, **options):

        def decorator(f):
            self.app.logger.debug(f"Registered service using decorator")
            if 'slug' in options:
                self.register_service(name, f(name=options['slug']))
            else:
                self.register_service(name, f())
            return f

        return decorator

    def startup_parameter_validation(self, kwargs):
        pass

    def shutdown(self):
        self.app.logger.warning("Manual shutdown")
        self.app.extensions['db_handler'].close_all()


class Server(Kernel, Command):
    socketio: SocketIO = None
    db_session: DbHandler = None
    is_working: IsWorking = None
    system_clock: SystemClock = None
    cache: Cache = None
    help = description = "Run FMeter server."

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
        Option('--locale',
               dest='BABEL_DEFAULT_LOCALE',
               default='hu',
               choices=[
                   'hu',
                   'en'
               ],
               help="Set the locale, could be 'en' or 'hu'"),
        Option('--workstation', '-w',
               dest='workstation',
               default='hun_tarnok_khrh',
               help="Set the current workstation, by slug, default=hun_tarnok_khrh"),
        Option('--disable-measure', dest='disable_measure', action='store_true', help="Disable measurement"),
        Option(
            '--disable-db-replication',
            dest='disable_db_replication',
            action='store_true',
            help="Disable <DbReplication>"
        ),
        Option(
            '--disable-db-cleanup',
            dest='disable_db_cleanup',
            action='store_true',
            help="Disable <DbCleanup>"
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
        Option('--db-uri',
               dest='db_uri',
               default='postgresql://fmeter:qwe123@localhost:5432',
               help="Set the currently used database URI, postgresql://<USER>:<PW>@<HOST>:<PORT>"),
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
        self.app.logger.handlers.clear()

        Babel(self.app)

        self.instantiate_resource_manager()

        self.app.logger.info('Initialize matplotlib')
        self.init_matplotlib()

        # from fmeter.extensions import login_manager
        # login_manager.init_app(self.fmeter)
        self.app.logger.info('Initialize socket communication')
        self.init_socket_communication()

        self.app.logger.info("Importing measure services")
        self.import_measurement_services()

        self.app.logger.info("Registering blueprints")
        self.register_blueprints()

        self.app.logger.info("Registering Error views")
        register_error_views(self.app)

        self.app.logger.info("Initialize middlewares")
        self.register_middlewares()

        """
        Handling DISABLED modules based on config
        """
        if not self.app.config['DISABLE_MEASURE']:
            self.app.logger.info('Initialize queues')
            self.init_queues()
        else:
            self.app.logger.warning("Measurement is DISABLED, none of the measurement functionality working")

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

        from fmeter.service_requests import new_event_log
        from fmeter.models import EventType
        new_event_log(
            message="FMeter elindult",
            type=EventType.SERVER_STARTED
        )

        def signal_handler(signal, frame):
            import fmeter
            kernel = fmeter.get_kernel()
            kernel.shutdown()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        # TODO: rá kell nézni, miért nincs a SIKILL benne
        # signal.signal(signal.SIGKILL, signal_term_handler)

        self.app.logger.info("Running sockets...")

        self.print_startup_info()

        self.socketio.run(
            app=self.app,
            host=self.app.config['SOCKET_HOST'],
            port=self.app.config['PORT'],
            use_reloader=self.app.config['USE_RELOADER']
        )

    @property
    def current_workstation(self):
        """
        :return: Always returns the currently set workstation, ? duplicate of 'self.workstation' ?
        """
        if self.workstation is None:
            from fmeter.models import Workstation, db_session
            self.workstation = db_session.query(Workstation).filter_by(slug=self.workstation_slug).one_or_none()
        return self.workstation

    def init_workstation(self, workstation: str):
        """
        Setting the kernel level workstation
        :param workstation: Name of workstation ( slug )
        :return:
        """
        try:
            from fmeter.models import (
                Workstation,
                db_session
            )

            self.app.logger.info(f"Set workstation: { workstation }")
            self.workstation_slug = workstation

            self.workstation = db_session.query(Workstation).filter_by(slug=workstation).one_or_none()

            if self.workstation is None:
                raise ApplicationException(message=f"No workstation found with name '{ workstation }'")

        except BaseException as ex:
            self.app.logger.error(str(ex))
            traceback.print_exc()
            raise ApplicationException(
                cause=ex,
                message='Workstation initialization failed'
            )

    def startup_parameter_validation(self, kwargs):
        """
        Safety check that all the neccesary parameters are provided.
        :param kwargs: startup parameters
        """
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
        """
         Creating instances of QueueHandler, one per queue.
        """

        try:
            from fmeter.models import Workstation, db_session
            from fmeter.queue_handler import QueueHandler

            for queue_id in self.workstation.queue_ids:
                queue_handler = QueueHandler(
                    app=self.app,
                    socketio=self.socketio,
                    queue_id=queue_id
                )

                self.register_service(f"queue_handler_{queue_id}", queue_handler)

        except BaseException as ex:
            traceback.print_exc()
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Measurement queues initialization failed')

    def init_services(self):
        """
        Create all the initial service instances
        """

        if not self.app.config['DISABLE_IS_WORKING']:
            is_working = IsWorking(app=self.app)
            self.app.logger.info('Initialized IsWorking')
            self.register_service(
                name=is_working.slug,
                service=is_working
            )
        else:
            self.app.logger.warning('IsWorking is DISABLED')

        system_clock = SystemClock(app=self.app)
        self.register_service(
            name=system_clock.slug,
            service=system_clock
        )

        if not self.app.config['DISABLE_DB_REPLICATION']:
            db_replication = DbReplication(app=self.app)
            self.register_service(
                name=db_replication.slug,
                service=db_replication
            )
        else:
            self.app.logger.warning('DbReplication is disabled')

        if not self.app.config['DISABLE_DB_CLEANUP']:
            db_cleanup = DbCleanup(app=self.app)
            self.register_service(
                name=db_cleanup.slug,
                service=db_cleanup
            )
        else:
            self.app.logger.warning('DbCleanup is disabled')

        export = Export(app=self.app)
        self.register_service(
            name=export.slug,
            service=export
        )

        host_diagnostics = HostDiagnostics(app=self.app)
        self.register_service(
            name=host_diagnostics.slug,
            service=host_diagnostics
        )

        if not self.app.config['DISABLE_SCHEDULER']:
            from fmeter.schedulemanager import ScheduleManager
            schedule_manager = ScheduleManager()
            self.register_service('schedule_manager', schedule_manager)
        else:
            self.app.logger.warning('Schedule manager is disabled')

    def init_matplotlib(self):
        import matplotlib
        matplotlib.use('Agg')
        if matplotlib.get_backend() == 'agg':
            self.app.logger.debug(f"Matplotlib backend is set to {matplotlib.get_backend()}")
        else:
            raise ApplicationException(
                message=f"Unable to set Matplotlib backend to Agg, current is {matplotlib.get_backend()}"
            )

    def run_scheduler(self):
        class FMeterMeasureJobStore(SQLAlchemyJobStore):
            """
            Custom patched version of JobStore to handle the trigger function name change
            """

            def _get_jobs(self, *conditions):
                jobs = []
                selectable = select([self.jobs_t.c.id, self.jobs_t.c.job_state]). \
                    order_by(self.jobs_t.c.next_run_time)
                selectable = selectable.where(*conditions) if conditions else selectable

                failed_job_ids = set()
                for row in self.engine.execute(selectable):
                    try:
                        jobs.append(self._reconstitute_job(row.job_state))

                    except LookupError:
                        self._logger.exception('Job lookup failed attempting to auto-migrate', row.id)

                        job_to_modify = pickle.loads(row.job_state)

                        from fmeter.schedulemanager import ScheduleManager
                        job_to_modify['func'] = obj_to_ref(ScheduleManager.insert_into_queue_handler)

                        update = self.jobs_t.update().values(**{
                            'job_state': pickle.dumps(job_to_modify, self.pickle_protocol)
                        }).where(self.jobs_t.c.id == row.id)

                        self.engine.execute(update)

                    except BaseException:
                        self._logger.exception('Unable to restore job "%s" -- removing it', row.id)
                        failed_job_ids.add(row.id)

                # Remove all the jobs we failed to restore
                if failed_job_ids:
                    delete = self.jobs_t.delete().where(self.jobs_t.c.id.in_(failed_job_ids))
                    self.engine.execute(delete)

                return jobs

        try:

            db = self.service('db')  # type: SQLAlchemy
            scheduler = BackgroundScheduler(
                jobstores={
                    'default': FMeterMeasureJobStore(engine=db.engine, tablename='scheduled_jobs')
                },
                executors={
                    'default':     ThreadPoolExecutor(20),
                },
                job_defaults={
                    'coalesce':      False,
                    'max_instances': 1
                },
                timezone=utc
            )

            scheduler.start()

            self.register_service('scheduler', scheduler)

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Scheduler initialization failed')

    def register_blueprints(self):
        """
        Importing all the blueprints then registering them with the 'app' instance
        """
        self.app.logger.info("Registering blueprints ...")
        from fmeter.controllers.workstation_settings.antenna import blueprint as ws_antenna_blueprint
        from fmeter.controllers.workstation_settings.globalvar import blueprint as ws_globals_blueprint
        from fmeter.controllers.workstation_settings.equipment import blueprint as ws_equipment_blueprint
        from fmeter.controllers.workstation_settings.user import blueprint as ws_user_blueprint
        from fmeter.controllers.measurements.measurements import bp as measurements_blueprint
        from fmeter.controllers.measurements.time_series import bp as time_series_blueprint
        from fmeter.controllers.measurements.export import bp as export_blueprint
        from fmeter.controllers.home import bp as home_blueprint
        from fmeter.controllers.auth import blueprint as auth_blueprint
        from fmeter.controllers.schedule import bp as schedule_blueprint
        from fmeter.controllers.services import blueprint as services_blueprint
        from fmeter.controllers.data import blueprint as data_blueprint
        from fmeter.controllers.eventlog import blueprint as eventlog_blueprint
        from fmeter.controllers.map_tiles import blueprint as map_tiles_blueprint

        blueprints = {
            measurements_blueprint,
            export_blueprint,
            time_series_blueprint,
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
        }

        for blueprint in blueprints:
            self.app.logger.debug(f"<Blueprint[{blueprint.name}]> registered ")
            self.app.register_blueprint(blueprint)

        from fmeter.controllers import register_base_views
        register_base_views(self.app)

    def import_measurement_services(self):
        # FIXME: MeasureService registration
        # I know this looks weird...
        # These imports are necessary for MeasureServices to register, ! DO NOT DELETE !
        from fmeter.measurements import measurement_class_list
        for MeasurementClass in measurement_class_list:
            instance = MeasurementClass(app=self.app)
            self.register_service(name=instance.name, service=instance)

        # These imports are necessary for MeasureForms to register, ! DO NOT DELETE !
        from fmeter.forms.measurements.urh_demodulation import URHDemodulationForm
        from fmeter.forms.measurements.adam_relay import AdamRELAYForm
        from fmeter.forms.measurements.antenna_rotator import AntennaROTATORForm
        from fmeter.forms.measurements.duodem import DuodemForm
        from fmeter.forms.measurements.esmb_fft_frequency_corr import FieldStrengthESMBFFTCorrForm
        from fmeter.forms.measurements.esmb_urh import EsmbURHForm
        from fmeter.forms.measurements.fft_frequency_corr import FftFrequencyCorrForm
        from fmeter.forms.measurements.field_strength_ek import FieldStrengthEKForm
        from fmeter.forms.measurements.field_strength_esmb import FieldStrengthESMBForm
        from fmeter.forms.measurements.field_strength_esmb_fft import FieldStrengthESMBFFTForm
        from fmeter.forms.measurements.field_strength_hp import FieldStrengthHPForm
        from fmeter.forms.measurements.frequency_ek_fft import FrequencyEKFFTForm
        from fmeter.forms.measurements.gps_request import GPSRequestForm
        from fmeter.forms.measurements.miki_selector import MikiSELECTORForm
        from fmeter.forms.measurements.narda import NardaForm
        from fmeter.forms.measurements.occupancy_hp import OccupancyHPForm
        from fmeter.forms.measurements.sat_tandberg import SATTandbergForm
        from fmeter.forms.measurements.urh_band_measure_hp import URHBandMeasureHPForm
        from fmeter.forms.measurements.urh_band_measure_hp_tandberg import URHBandMeasureHPTandbergForm
        from fmeter.forms.measurements.urh_demodulation import URHDemodulationForm

    def register_middlewares(self):
        self.app.logger.info("Registering the middlewares")
        self.app.wsgi_app = MethodMiddleware(self.app.wsgi_app)

        """
        Serving static files directly
        """
        self.app.wsgi_app = StaticMiddleware(
            app=self.app.wsgi_app,
            static_root='static',
            static_dirs=[os.path.join(os.path.dirname(__name__), 'fmeter/static')]
        )

        """
        Debug Tool for SQL Query-s ( localhost:5000/__sqltap__ )    
        docs: https://github.com/inconshreveable/sqltap
        """
        self.app.wsgi_app = SQLTapMiddleware(app=self.app.wsgi_app)

        self.cache = Cache(
            app=self.app,
            config={
                'CACHE_TYPE':             "simple",  # Flask-Caching related configs
                'CACHE_DEFAULT_TIMEOUT':  300
            }
        )

    def print_startup_info(self):
        import git

        try:
            print(git.__version__)

            repo = git.Repo()

            print("lessgo")

            commit_message = "\n".join(["\t\t" + row for row in repo.head.object.message.strip().split("\n")])

            print(f"""
            \033[0;34m
            ==================================================================================
            
                   _____                             ________  ___     __           
                  / ___/____ _____ _____ __  __     / ____/  |/  /__  / /____  _____
                  \__ \/ __ `/ __ `/ __ `/ |/_/    / /_  / /|_/ / _ \/ __/ _ \/ ___/
                 ___/ / /_/ / /_/ / /_/ />  <     / __/ / /  / /  __/ /_/  __/ /    
                /____/\__,_/\__, /\__,_/_/|_|    /_/   /_/  /_/\___/\__/\___/_/     
                           /____/                                                   
    
    
                Verzió: {__import__('fmeter').__version__}
                Branch: {repo.active_branch.name}
                Commit: {repo.head.object.hexsha[:7]}
                {commit_message}
                
                FMeter PID: {os.getpid()}
            =================================================================================
            \033[0m
            """)

            services = "Services:\n"

            for key, value in self.service_instances.items():
                services += "\t%s[ %s ]\n" % (str(key).ljust(35), str(value))

            self.app.logger.info(services)
        except BaseException as ex:
            self.app.logger.error(f"Unable to build and print startup info")

    def shutdown(self):
        try:
            self.app.logger.warning('Application shut down')

            from fmeter.service_requests import new_event_log
            from fmeter.models import EventType
            new_event_log(
                message="FMeter leállt",
                type=EventType.SERVER_STOPPED
            )

            self.app.logger.warning("Application shut down")

            if not self.app.config['DISABLE_SCHEDULER']:
                scheduler = self.service('scheduler')
                scheduler.shutdown()

            super().shutdown()

            self.socketio.stop()
        except BaseException as e:
            self.app.logger.error(e)


class FmeterShell(FlaskShell, Kernel):
    help = description = "Runs a Python shell inside Flask application context."

    option_list = Kernel.option_list

    def __init__(
        self,
        app,
        kernel_registry,
        banner=None,
        make_context=None,
        use_ipython=True,
        use_bpython=True
    ):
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
    commands: set = {}
    current_kernel: Kernel = None

    def set_current_kernel(self, _kernel):
        self.current_kernel = _kernel

    def get_current_kernel(self) -> Kernel:
        return self.current_kernel
