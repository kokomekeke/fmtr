from equipments.equipment_base import Equipment, kernel
import time
import random

@kernel.service_decorator('gps_request_eq')
class EquipmentGPSRequest(Equipment):

    def config(self, parameters):
        self.check_parameters([ "ip_addr_f", "port_f" ], parameters)
        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        ipaddr = str(parameters["ip_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            gps_coordinates='$GPRMC,161403.00,A,4722.84,N,01852.64,E,0.0,0.0,040118,0.0,E*56'
            measure_splitted=gps_coordinates.split(',')
            measure_result_n=measure_splitted[3]
            measure_result_e = measure_splitted[5]

            res_n=str(random.randint(-1400, -800) / 10)
            res_e=str(random.randint(-1400, -800) / 10)

            lock_choices = ['A', 'V']
            locked = random.choice(lock_choices)


            yield dict(
                time=start_time,
                locked=locked,
                result_n=res_n,
                result_e=res_e
            )


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
