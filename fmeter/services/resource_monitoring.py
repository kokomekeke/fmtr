import os
import datetime
import threading
import platform
import datetime
import time
import psutil
from sqlalchemy import asc


from .base import FlaskExtension


class ResourceMonitoring(FlaskExtension):
    DEFAULT_INTERVAL: int = 15  # seconds
    SOCKETIO_CHANNEL: str = 'resource_monitoring'

    def __init__(self, app=None):
        FlaskExtension.__init__(self, app=app)

        self.instruments = []

        self.thread = threading.Thread(
            target=self.work,
            name=f"Thread[<{ self.__class__.__name__ }>]",
            daemon=True
        )
        self.thread.start()

    def load_static(self):
        from fmeter.models import (
            Instrument,
            db_session
        )

        workstation_id = 1

        for instrument in db_session.query(Instrument) \
                                    .filter_by(workstation_id=workstation_id) \
                                    .order_by(asc(Instrument.name)) \
                                    .all():

            self.instruments.append({
                'slug': instrument.slug,
                'name': instrument.name,
                'type': "NaN",
                'visa_addr': instrument.visa_addr,
                'state': 0,
                'parameters': instrument.parameters
            })

    @property
    def interval(self) -> int:
        return self.DEFAULT_INTERVAL

    @property
    def devices(self) -> list:
        raise NotImplementedError

    @property
    def state(self) -> dict:
        return {
            'instruments': self.instruments,
            'devices':     self.devices,
        }

    def work(self):
        while True:
            try:
                self.socketio.emit(self.SOCKETIO_CHANNEL, self.state)
            except BaseException as ex:
                self.logger.error(f"Unable to emit message ({ex}) on SocketIO")

            time.sleep(self.interval)
