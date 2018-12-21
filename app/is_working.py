import time
import re
import subprocess
from datetime import datetime
from threading import Thread

from sqlalchemy import asc
from app.exceptions import ApplicationException


class IsWorking:
    def __init__(self, app=None):
        self.app = None
        self.thread = None
        self.equipment_states = None
        self.logged_in_users = None
        self.system_clock = None
        self.connections = None
        self.last_connection_update = 0

        if app:
            self.init_app(app)

    def init_app(self, app):
        app.is_working = self  # Attach is_working instance to current_app context
        self.app = app  # App proxy to be used inside this class

        self.load_static()
        self.load_static_connection_info()

        self.start_on_thread()

    def load_static(self):
        import app
        from app.models import db_session
        from app.models import Equipment

        with app.kernel().app.app_context():
            equipments = db_session.query(Equipment).filter_by(
                workstation_id=app.kernel().workstation.id
            ).order_by(asc(Equipment.name)).all()

            self.equipment_states = []
            for equipment in equipments:

                # Splitting up equipment name for frontend use
                code = equipment.name.split(" ")[0]
                detail = " ".join(equipment.name.split(" ")[1:])

                self.equipment_states.append(dict(
                                       slug=equipment.slug,
                                       name=dict(code=code,
                                                 detail=detail),
                                       que_id=equipment.que_id,
                                       running_measure=None,
                                       is_running=None,
                                       alert_level=None,
                                      ))

    def load_static_connection_info(self):
        import app
        import config
        from app.models import db_session
        from app.models import Equipment

        self.connections = []

        # TODO: Valami kevésbé beégetett megoldás...
        '''
            Manually register 
            - system IPs
            - ETH-GPIB converters
        '''
        if app.kernel().workstation.id == 1:  # AH-KHRH allomas
            self.connections.append(dict(slug="eth_gpib1",
                                            name="ETH-GPIB-1",
                                            type="IP",
                                            address=str(config.Config.ETH_GPIB1_HOST),
                                            state=None))

            self.connections.append(dict(slug="eth_gpib2",
                                            name="ETH-GPIB-2",
                                            type="IP",
                                            address=str(config.Config.ETH_GPIB2_HOST),
                                            state=None))

            self.connections.append(dict(slug="storage",
                                            name="STORAGE szerver",
                                            type="IP",
                                            address=str(config.Config.STORAGE_HOST),
                                            state=None))
        else:
            self.connections.append(dict(slug="storage",
                                            name="STORAGE szerver",
                                            type="IP",
                                            address=str(config.Config.STORAGE_HOST),
                                            state=None))

    def update_logged_in_users(self):
        import app
        from app.models import User
        with app.kernel().app.app_context():
            self.logged_in_users = User.logged_in_users()
        

    def as_dict(self):
        """
        Get current values from instance
            for example: current_app.is_working['system_clock']
        :return: dict of instances current values
        """
        return dict(system_clock=self.system_clock,
                    logged_in_users=self.logged_in_users,
                    equipment_states=self.equipment_states,
                    connections=self.connections)

    def start_on_thread(self):
        try:
            self.thread = Thread(target=self.worker)
            self.thread.daemon = True
            self.thread.start()

            self.app.logger.info('IsWorking started')

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Starting IsWorking failed.')

    def worker(self):
        import app
        while True:
            try:
                self.update_system_clock()
                self.update_states()
                self.update_logged_in_users()

                if self.last_connection_update > 60:
                    self.update_connections()
                    self.last_connection_update = 0
                self.last_connection_update += self.app.config['IS_WORKING_UPDATE_INTERVAL']

            except BaseException as ex:
                self.app.logger.error('Update is_working failed. %s' % str(ex))

            try:
                app.kernel().socketio.emit('is_working', self.as_dict())
            except BaseException as ex:
                self.app.logger.error('Sending is_working over socket failed. %s' % str(ex))

            time.sleep(self.app.config['IS_WORKING_UPDATE_INTERVAL'])

    def update_system_clock(self):
        self.system_clock = dict(date=datetime.now().strftime("%Y-%m-%d"),
                                 time=datetime.now().strftime("%H:%M:%S"))

    def update_states(self):
        try:
            import app

            for equipment_state in self.equipment_states:
                slug = equipment_state['slug']

                running_job = app.kernel().service('queue_handler_%d' % equipment_state['que_id']).running_job

                equipment_state['is_running'] = app.kernel().service(slug).get_is_working()
                equipment_state['alert_level'] = app.kernel().service(slug).get_alert_level()
                equipment_state['running_measure'] = running_job['measure_name'] if running_job and equipment_state['is_running'] else ""

        except BaseException as ex:
            app.kernel().app.logger.error('Failed to update equipment states. %s' % str(ex))

    def update_connections(self):
        """
            TODO: A kapcsolatok ellenorzeset nem itt ezen a szinten kellene elvegezni.
        """
        for connection in self.connections:
            if connection['type'] == "IP":
                try:
                    subprocess.check_call(['ping', '-c 1', '-W 1',
                                          str(connection['address'])],
                                          stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL)
                    connection['state'] = 0
                except BaseException as ex:
                    self.app.logger.error('IP equipment did not respond. ( %s )' % str(ex))
                    connection['state'] = 1
            else:
                connection['state'] = -1
