from equipments.equipment_base import *
import time
import random

@kernel.service_decorator('occupancy_hp_eq')
class EquipmentOccupancyHP(Equipment):

    def config(self, parameters):
        self.check_parameters(["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f",
                               "ref_level_f", "tracemode_f", "inp_att_f"], parameters)
        print('sch type in dev conf:' + str(parameters["start_time_sch"]))
        print('sch type in dev conf:' + str(parameters["sch_type"]))

        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        no_of_values = 401
        print('sch type in dev:'+str(parameters["start_time_sch"]))
        print('sch type in dev:'+str(parameters["sch_type"]))


        for x in range(0, int(interval / period)):
            start_time = time.time()

            yield dict(
                time=start_time,
                result=(', '.join([str(random.randint(-120, -80)) for k in range(no_of_values)]).strip("\r\n\t").split(',')),
                sweep_time=random.randint(0, 100)
            )

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
