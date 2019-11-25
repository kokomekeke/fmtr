import time
import subprocess
import threading
import eventlet

from flask import jsonify

from datetime import datetime
from eth_gpib import test_resource_manager

from ..base import FlaskExtension
from .dao import IsWorkingDataAccessObject


class IsWorking(FlaskExtension):
    REFRESH_INTERVAL = 1
    INSTRUMENT_REFRESH_INTERVAL = 20
    POOL_SIZE = 10

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.pool = eventlet.GreenPool(size=self.POOL_SIZE)
        self.dao = IsWorkingDataAccessObject()

        self.app.add_url_rule(
            rule='/api/services/is_working/devices',
            endpoint='api_devices',
            view_func=lambda: jsonify(self.devices)
        )

        self.app.add_url_rule(
            rule='/api/services/is_working/instruments',
            endpoint='api_instruments',
            view_func=lambda: jsonify(self.instruments)
        )

        self.stopwatch = 20
        self.update()  # Initial update
        self.thread = threading.Thread(
            name=f"Thread[{ self }]",
            target=self.work,
            daemon=True
        )
        self.thread.start()

    @property
    def devices(self) -> list:
        return self.dao.devices

    @property
    def instruments(self) -> list:
        return self.dao.instruments

    @property
    def logged_in_users(self):
        return self.dao.logged_in_users

    def update_logged_in_users(self):
        """
        Update the list of the currently active users
        """
        from fmeter.models import User
        with self.app.app_context():
            self.dao.logged_in_users = User.logged_in_users()

    def update_equipments(self):
        try:
            import fmeter
            for equipment in self.dao.equipments:
                slug = equipment['slug']

                running_job = fmeter.get_kernel().service('queue_handler_%d' % equipment['que_id']).running_job

                equipment['is_running'] = fmeter.get_kernel().service(slug).get_is_working()
                equipment['alert_level'] = fmeter.get_kernel().service(slug).get_alert_level()

                equipment['running_measure'] = running_job['measure_name'] if running_job and equipment['is_running'] else ""

        except BaseException as ex:
            self.app.logger.error('Failed to update equipment states. %s' % str(ex))

    def update_instruments(self):

        for instrument in self.dao.instruments:

            self.pool.spawn(self.update_instrument,
                            instrument['slug'],
                            instrument['visa_addr'],
                            instrument['parameters'])

    def update_instrument(self, slug, visa_addr, instr_parameters):
        try:
            import fmeter

            #instr_parameters='BAUDRATE:9600::QRYCMD:C'

            state = test_resource_manager(visa_addr, comm_parameters=instr_parameters)
            if state == -1:
                self.log_event(slug)

            self.set_instrument_state(slug, state)

        except BaseException as ex:
            self.app.logger.error('Failed to update instrument (%s) state. %s' % str(slug, ex))

    def update_devices(self):
        for device in self.dao.devices:
            self.pool.spawn(self.update_device, device)

    def update_device(self, device):
        """
            TODO: A kapcsolatok ellenorzeset nem itt ezen a szinten kellene elvegezni.
        """
        if device['type'] == "IP":
            try:
                subprocess.check_call(['ping', '-c 1', '-W 1',
                                      str(device['address'])],
                                      stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL)
                device['state'] = 1
            except BaseException as ex:
                self.logger.warning(f"IP device ( { device['address'] } ) did not respond.")
                device['state'] = -1
        else:
            device['state'] = 0

    def update(self):
        """
        Update function called every tick by worker process
        :return:
        """
        self.update_equipments()

        if self.stopwatch > self.INSTRUMENT_REFRESH_INTERVAL:
            self.update_logged_in_users()
            self.update_instruments()
            self.update_devices()
            self.stopwatch = 0

        self.stopwatch += self.REFRESH_INTERVAL

    def work(self):
        while True:
            try:
                self.update()
            except BaseException as ex:
                self.app.logger.error('Update is_working failed. %s' % str(ex))

            """
            Pushing is_working data to Frontend over websocket.
            """
            try:
                if self.dao.last_dump != self.dao.json:
                    self.emit()
                    self.dao.last_dump = self.dao.json
            except BaseException as ex:
                self.app.logger.error('Sending <IsWorking> over socket failed. %s' % str(ex))

            time.sleep(self.REFRESH_INTERVAL)

    def set_instrument_state(self, slug, state):
        """
            States:
                -1 Hiba van
                 0 Ismeretlen
                 1 minden ok
                 2 VISA mode
        """
        for instrument in self.dao.instruments:
            if instrument['slug'] == slug:
                instrument['state'] = state

    def emit(self):
        import fmeter
        fmeter.get_kernel().socketio.emit('is_working', self.dao.mapped_to_dict)

    @staticmethod
    def log_event(inst_slug):
        import fmeter
        from fmeter.models import db_session
        from fmeter.models import EventLog
        with fmeter.get_kernel().app.app_context():
            db_session.add(EventLog(
                timestamp=datetime.now(),
                message="Kommunikációs hiba %s műszeren" % inst_slug
            ))
            db_session.commit()
            db_session.close_session(thread_id=threading.get_ident())

    """
    Audio disable/enable functionality
    """
    def audio_can_play(self, id):
        for equipment in self.dao.equipments:
            if equipment['id'] == id:
                return equipment['audio']

    def toggle_audio(self, slug):
        for equipment in self.dao.equipments:
            if equipment['slug'] == slug:
                equipment['audio'] = not equipment['audio']

        self.emit()  # Force emit for the toggle indicator
