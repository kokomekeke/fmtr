from equipments.equipment_base import Equipment, kernel
import time
import random


@kernel.service_decorator('occupancy_hp_eq')
class EquipmentOccupancyHP(Equipment):

    def config(self, parameters):
        print('all hp config parameters' + str(parameters))
        self.check_parameters([
            "start_f",
            "stop_f",
            "gpib_addr_f",
            "det_f",
            "rbw_f",
            "rbw_vbw_f",
            "ref_level_f",
            "tracemode_f",
            "inp_att_f"
        ],
            parameters)

        time.sleep(1)

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters):

        print('all hp meas parameters' + str(parameters))
        self.check_parameters([
            "gpib_addr_f",
            "interval",
            "period"
        ], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        no_of_values = 401

        # FIXME: ki vele, vagy log
        # print('sch start in meas:'+str(self.sch_star))
        # print('sch typ in meas:' + str(self.sch_typ))

        reference = int(random.randint(1000, 2000)) + 107

        for x in range(0, int(interval / period)):
            start_time = time.time()

            print('hp measure started' + str(start_time) + ':' + str(x))

            yield dict(
                time=start_time,
                result=(', '.join([str(random.randint(-120, -80)) for k in range(no_of_values)]).strip("\r\n\t").split(
                    ',')),
                sweep_time=float(random.randint(0, 100)),
                attenuator=random.randint(0, 100),
                reference=reference
            )

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
