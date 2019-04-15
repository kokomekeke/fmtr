from equipments.equipment_base import Equipment, kernel
import time
import random

@kernel.service_decorator('esmb_urh_eq')
class EquipmentEsmbURH(Equipment):

    def config(self, parameters):
        self.check_parameters(["frequency_f", "ip_addr_esmb_f", "port_esmb_f", "det_f", "meas_time_f", "bw_f", "dem_f",
                               "divider_f"], parameters)
        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["ip_addr_esmb_f", "port_esmb_f", "interval", "period"], parameters)

        ipaddr = str(parameters["ip_addr_esmb_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            yield dict(
                time=start_time,
                result=str(random.randint(-1400, -800) / 10),
                amp_k_fact=30,
                # TODO: kéretik pontosítani.
                offset_freq=float(random.randint(0, 1000)),
                bandw=float(random.randint(0, 100))
            )

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
