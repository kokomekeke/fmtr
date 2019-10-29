from equipments.equipment_base import Equipment, kernel
import time
import random
import fmeter


@kernel.service_decorator('duodem_eq')
class EquipmentDuodem(Equipment):

    def config(self, parameters):

        time.sleep(1)

    def measure(self, parameters):
        counter=1
        self.check_parameters(["interval", "period"], parameters)

        interval = int(parameters["interval"])
        period = int(parameters["period"])
        start = time.time()

        for x in range(0, int(interval / period)):
            start_time = time.time()

            act_time = time.time()



            fmeter.get_kernel().service('duodem').cnt = counter
            yield dict(
                time=act_time,
                result=str(-110),
                decoded_rds=str(random.randint(-1400, -800) / 10),
                decoded_ps=str(random.randint(-1400, -800) / 10),
                max_index=str((random.randint(-400, 800) / 10)/1.4),
                pilot_index=str(random.randint(-1400, -800) / 10),
                rds_index=str(random.randint(-1400, -800) / 10),
                mpx_fast_avg=str(random.randint(-8, 8)/1.4),
                mpx_itu_avg=str(random.randint(-8, 8)/1.5),
                last_max_index=str(random.randint(-6, 6)/1.5),
                pi_bytes=str(random.randint(-1400, -800) / 10),
                esmb_median=str(random.random()),
                start_for_chart=start,
                act_for_chart=act_time,
                esmb_level=str(random.random()),
                esmb_freq=str(random.random()),
                att_stat=str(random.random()),
                real_frequency=str(random.random()),
                calc_over=str(random.random()),
                offs_freq=str(random.random()),
                itu_calc_max = 0,
                index_calc_max = 0
            )
            counter += 1

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
