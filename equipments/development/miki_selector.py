from equipments.equipment_base import Equipment, kernel
import time
import random


@kernel.service_decorator('field_strength_esmb_eq')
class EquipmentMikiSELECTOR(Equipment):

    def __init__(self) -> None:
        super().__init__()

    def config(self, parameters):
        super().config(parameters)
        self.check_parameters([
            "frequency_f",
            "ip_addr_f",
            "port_f",
            "det_f",
            "meas_time_f",
            "bw_f",
            "dem_f",
            "divider_f"
        ],
            parameters)
        time.sleep(1)

    def measure(self, parameters):
        super().measure(parameters)

        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        ipaddr = str(parameters["ip_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            yield dict(time=start_time, result=str(random.randint(-1400, -800) / 10), amp_k_fact=30)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
