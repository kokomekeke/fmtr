from equipments.equipment_base import Equipment, kernel
import time
import random


@kernel.service_decorator('field_strength_hp_eq')
class EquipmentFieldStrengthHP(Equipment):

    def config(self, parameters):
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
        ], parameters)
        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        # end_time = time.time()

        start_time = time.time()

        for x in range(0, int(interval / period)):

            end_time = time.time()
            yield dict(
                time=start_time,
                result=str(random.randint(-120, -80)),
                sweep_time=random.randint(0, 100),

                start_time=start_time,
                end_time=end_time,
                time_domain_result=[
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                    random.randint(-120, -80),
                ],
                attenuator=20,
                reference=10
            )


            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
