import time
from datetime import datetime
from threading import Thread

from sqlalchemy import asc
from app.exceptions import ApplicationException


class IsWorking:
    def __init__(self, app=None):
        self.app = None
        self.thread = None

        if app:
            self.init_app(app)

    def init_app(self, app):
        self.app = app
        self.start_on_thread()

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
                app.kernel().socketio.emit('is_working', dict(system_clock=self.get_datetime(),
                                                              equipment_states=self.get_equipment_states()))
            except BaseException as ex:
                self.app.logger.error('Sending is_working over socket failed. %s' % str(ex))

            time.sleep(self.app.config['IS_WORKING_UPDATE_INTERVAL'])

    @staticmethod
    def get_datetime():
        return dict(date=datetime.now().strftime("%Y-%m-%d"),
                    time=datetime.now().strftime("%H:%M:%S"))

    @staticmethod
    def get_equipment_states():
        # FIXME: Egyelore ezt itt le egyszerusitettem a teszteles kedvert:
        # if app.all_view_permission.can():
        #     eq_list = db_session.query(Equipment).filter_by(
        #         workstation_id=app.kernel().workstation.id
        #     ).order_by(asc(Equipment.name)).all()
        # else:
        #     eq_list = db_session.query(Equipment).filter_by(
        #         workstation_id=app.kernel().workstation.id
        #     ).join(Equipment.roles).join(Role.users).filter_by(
        #         id=current_user.id
        #     ).order_by(asc(Equipment.name)).all()
        try:
            import app
            from app.models import db_session
            from app.models import Equipment
            #from app.scheduler import SLUG_TO_QUEID_RESOLVER

            with app.kernel().app.app_context():
                eq_list = db_session.query(Equipment).filter_by(
                    workstation_id=app.kernel().workstation.id
                ).order_by(asc(Equipment.name)).all()

                states = []

                for eq in eq_list:
                    running_job = app.kernel().service('queue_handler_%d' % (db_session.query(Equipment).get(eq.id))).running_job
                    is_running = app.kernel().service(eq.slug).get_is_working()
                    alert_level = app.kernel().service(eq.slug).get_alert_level()

                    if running_job and is_running:
                        running_measure = running_job['measure_name']
                    else:
                        running_measure = ""

                    states.append(dict(
                                       slug=eq.slug,
                                       name=dict(code=eq.name.split(" ")[0],
                                                 detail=" ".join(eq.name.split(" ")[1:])),
                                       running_measure=running_measure,
                                       is_running=is_running,
                                       alert_level=alert_level
                                      ))
                return states
        except BaseException as ex:
            app.kernel().app.logger.error('Failed reading equipment states. %s' % str(ex))
            return []
