from equipments.equipment_base import Equipment, kernel
import time
import random


@kernel.service_decorator('sat_tandberg_eq')
class EquipmentSATTandberg(Equipment):
    lock_state = False
    def config(self, parameters):

        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        self.lock_state=True
        ipaddr = str(parameters["ip_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])



        for x in range(0, int(interval / period)):
                start_time = time.time()
                result = dict(signal_level=int(random.randint(-100, 10)),
                              cn_ratio=int(random.randint(-100, 10)),
                              ebn_margin=int(random.randint(-100, 10)),
                              ber=0.00001345,
                              lock_state=2)
                current_lock = result['lock_state']
                if int(current_lock)==2:
                    yield dict(time=start_time, result=result)
                else:
                    result = dict(signal_level=int(0),
                                  cn_ratio=int(0),
                                  ebn_margin=int(0),
                                  ber=0,
                                  lock_state=3)
                    yield dict(time=start_time, result=result)
                    break

                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)


