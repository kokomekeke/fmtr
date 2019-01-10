import time
import subprocess
import eventlet
from datetime import datetime
from threading import Thread
from eth_gpib import test_resource_manager

from sqlalchemy import asc
from app.exceptions import ApplicationException


class IsWorking:
    def __init__(self, app=None):
        self.app = None
        self.thread = None
        self.logged_in_users = None
        self.system_clock = None

        self.equipments = []
        self.instruments = []
        self.devices = []

        # Unit: Seconds
        self.instrument_refresh_interval = 20
        self.refresh_interval = 1
        self.last_update = 20

        if app:
            self.init_app(app)

    def init_app(self, app):
        app.is_working = self  # Attach is_working instance to current_app context
        self.app = app  # App proxy to be used inside this class

        self.load_static()  # Loading static data structure to avoid frequent DB access

        self.update()
        self.start_on_thread()

    def load_static(self):
        import app
        import config
        from app.models import db_session
        from app.models import Equipment
        from app.models import Instrument

        workstation_id = app.kernel().workstation.id

        with app.kernel().app.app_context():

            """
            Loading equipments from DB
            """
            equipments_query = db_session.query(Equipment).filter_by(
                workstation_id=workstation_id
            ).order_by(asc(Equipment.name)).all()

            for equipment in equipments_query:
                self.equipments.append(dict(
                                       id=equipment.id,
                                       slug=equipment.slug,
                                       name=dict(code=equipment.code,
                                                 detail=equipment.detailed_name),
                                       que_id=equipment.que_id,
                                       visa_addr=equipment.visa_addr,
                                       running_measure=None,
                                       is_running=None,
                                       alert_level=None,
                                       audio=True,
                                      ))

            """
            Loading instruments from DB
            """
            instruments_query = db_session.query(Instrument).filter_by(
                workstation_id=workstation_id
            ).order_by(asc(Instrument.name)).all()

            for instrument in instruments_query:
                self.instruments.append(dict(
                    slug=instrument.slug,
                    name=instrument.name,
                    type="NaN",
                    visa_addr=instrument.visa_addr,
                    state=0
                ))

            # TODO: Valami kevésbé beégetett megoldás...
            '''
            Manually register 
            - system IPs
            - ETH-GPIB converters
            '''
            if workstation_id == 1:  # AH-KHRH allomas
                self.devices.append(dict(slug="eth_gpib1",
                                         name="ETH-GPIB-1",
                                         type="IP",
                                         address=str(config.Config.ETH_GPIB1_HOST),
                                         state=0))

                self.devices.append(dict(slug="eth_gpib2",
                                         name="ETH-GPIB-2",
                                         type="IP",
                                         address=str(config.Config.ETH_GPIB2_HOST),
                                         state=0))

                self.devices.append(dict(slug="storage",
                                         name="STORAGE szerver",
                                         type="IP",
                                         address=str(config.Config.STORAGE_HOST),
                                         state=0))
            else:
                self.devices.append(dict(slug="storage",
                                         name="STORAGE szerver",
                                         type="IP",
                                         address=str(config.Config.STORAGE_HOST),
                                         state=0))

    def update_logged_in_users(self):
        """
        Update the list of the currently active users
        :return:
        """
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
                    equipments=self.equipments,
                    devices=self.devices,
                    instruments=self.instruments)

    def update_system_clock(self):
        self.system_clock = dict(date=datetime.now().strftime("%Y-%m-%d"),
                                 time=datetime.now().strftime("%H:%M:%S"))

    def update_equipments(self):
        try:
            import app
            for equipment in self.equipments:
                slug = equipment['slug']

                running_job = app.kernel().service('queue_handler_%d' % equipment['que_id']).running_job

                equipment['is_running'] = app.kernel().service(slug).get_is_working()
                equipment['alert_level'] = app.kernel().service(slug).get_alert_level()

                equipment['running_measure'] = running_job['measure_name'] if running_job and equipment['is_running'] else ""

        except BaseException as ex:
            app.kernel().app.logger.error('Failed to update equipment states. %s' % str(ex))

    def update_instruments(self):
        pool = eventlet.GreenPool(size=10)

        for instrument in self.instruments:
            pool.spawn(self.update_instrument,
                       instrument['slug'],
                       instrument['visa_addr'])

        #pool.waitall()

    def update_instrument(self, slug, visa_addr):
        try:
            import app

            state = test_resource_manager(visa_addr)
            if state == -1:
                self.log_event(slug)

            self.set_instrument_state(slug, state)

        except BaseException as ex:
            app.kernel().app.logger.error('Failed to update instrument (%s) state. %s' % str(slug, ex))

    def update_devices(self):
        """
            TODO: A kapcsolatok ellenorzeset nem itt ezen a szinten kellene elvegezni.
        """
        for device in self.devices:
            if device['type'] == "IP":
                try:
                    subprocess.check_call(['ping', '-c 1', '-W 1',
                                          str(device['address'])],
                                          stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL)
                    device['state'] = 1
                except BaseException as ex:
                    self.app.logger.warning('IP equipment ( %s ) did not respond.' % str(device['address']))
                    device['state'] = -1
            else:
                device['state'] = 0

    def update(self):
        """
        Update function called every tick by worker process
        :return:
        """
        self.update_system_clock()
        self.update_equipments()
        self.update_logged_in_users()

        if self.last_update > self.instrument_refresh_interval:
            self.update_instruments()
            self.update_devices()
            self.update_equipments()

            self.last_update = 0

        self.last_update += self.refresh_interval

    def worker(self):
        """
        Worker function runs the IsWorking loop
        :return:
        """
        import app
        while True:
            try:
                self.update()
            except BaseException as ex:
                self.app.logger.error('Update is_working failed. %s' % str(ex))

            """
            Pushing is_working data to Frontend over websocket.
            """
            try:
                app.kernel().socketio.emit('is_working', self.as_dict())
            except BaseException as ex:
                self.app.logger.error('Sending is_working over socket failed. %s' % str(ex))

            time.sleep(self.refresh_interval)

    def start_on_thread(self):
        """
        Starting the IsWorking working process on a Thread
        :return:
        """
        try:
            self.thread = Thread(target=self.worker,
                                 daemon=True,
                                 name="Thread[ IsWorking ]")
            self.thread.start()

            self.app.logger.info('IsWorking started on thread: %s ' % self.thread.name)

        except BaseException as ex:
            self.app.logger.error(str(ex))
            raise ApplicationException(cause=ex, message='Starting daemon thread IsWorking failed.')

    def set_instrument_state(self, slug, state):
        """
            States:
                -1 Hiba van
                 0 Ismeretlen
                 1 minden ok
                 2 VISA mode
        """
        for instrument in self.instruments:
            if instrument['slug'] == slug:
                instrument['state'] = state

    @staticmethod
    def log_event(inst_slug):
        import app
        from app.models import db_session
        from app.models import EventLog
        with app.kernel().app.app_context():
            db_session.add(EventLog(
                timestamp=datetime.now(),
                message="Kommunikációs hiba %s műszeren" % inst_slug
            ))
            db_session.commit()
    """
    Audio disable/enable functionality
    """
    def audio_can_play(self, id):
        for equipment in self.equipments:
            if equipment['id'] == id:
                return equipment['audio']

    def toggle_audio(self, slug):
        for equipment in self.equipments:
            if equipment['slug'] == slug:
                equipment['audio'] = not equipment['audio']
