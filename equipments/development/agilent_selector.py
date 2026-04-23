from equipments.equipment_base import *
import time
import random
from threading import BoundedSemaphore

lock_agilent = BoundedSemaphore()


@kernel.service_decorator('agilent_selector_eq')
class EquipmentAgilentSELECTOR(Equipment):

    def __init__(self) -> None:
        super().__init__()

    def config(self, parameters):
        lock_agilent.acquire()
        self.logger.info('[DEV] Agilent config (simulated): %s' % parameters)
        time.sleep(0.5)

    def measure(self, parameters):
        self.check_parameters([
            'interval',
            'period',
            # 'channel_f',
        ], parameters)

        interval = int(parameters['interval'])
        period = int(parameters['period'])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            # Szimulált mérési adat
            result = str(round(random.uniform(-10.0, 10.0), 4))
            self.logger.debug('[DEV] Agilent simulated measurement: %s' % result)

            yield dict(time=start_time, result=result)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        lock_agilent.release()