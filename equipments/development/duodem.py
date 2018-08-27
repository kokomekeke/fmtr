from equipments.equipment_base import Equipment, kernel
import time
import random

@kernel.service_decorator('duodem_eq')
class EquipmentDuodem(Equipment):

    def config(self, parameters):

        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters([ "interval", "period"], parameters)


        interval = int(parameters["interval"])
        period = int(parameters["period"])
        start=time.time()

        for x in range(0, int(interval / period)):
            start_time = time.time()

            act_time = time.time()
            yield dict(time=act_time, result=str(-110), decoded_rds=str(random.randint(-1400, -800) / 10), decoded_ps=str(random.randint(-1400, -800) / 10),
                       max_index=str(random.randint(-400, 800) / 10), pilot_index=str(random.randint(-1400, -800) / 10), rds_index=str(random.randint(-1400, -800) / 10),
                       mpx_fast_avg=str(random.randint(-10, 20) / 10), mpx_itu_avg=str(random.randint(-10, 10) / 10), last_max_index=str(random.randint(0, 10)),
                       pi_bytes=str(random.randint(-1400, -800) / 10), start_for_chart=start, act_for_chart=act_time)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
