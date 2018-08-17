from equipments.equipment_base import Equipment, kernel
import time
import random


@kernel.service_decorator('sat_tandberg_eq')
class EquipmentSATTandberg(Equipment):

    def config(self, parameters):

        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        ipaddr = str(parameters["ip_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        for x in range(0, int(interval / period)):
            start_time = time.time()
            result=dict(signal_level = int(100),
            cn_ratio = int(10),
            ebn_margin = int(20),
            ber=0.00001)

            yield dict(time=start_time, result=result)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
