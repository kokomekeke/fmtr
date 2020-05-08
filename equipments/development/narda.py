import time
import random

from equipments.equipment_base import Equipment
from equipments.equipment_base import kernel


@kernel.service_decorator('narda_eq')
class EquipmentNarda(Equipment):

    def config(self, parameters):
        self.check_parameters(
            required_keys=[
                'start_f',
                'stop_f',
                'rbw_f',
                'vbw_f',
                'vbw_mode_f',
                'avg_f',
                'ip_addr_f',
                'avg_mode_f',
                'avg_f',
                'avg_time_f',
                'ref_level_f'
            ],
            parameters=parameters
        )
        time.sleep(1)

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters):
        self.check_parameters(
            required_keys=[
                'ip_addr_f',
                'tracemode_f',
                'det_f',
                'no_val_f',
                'interval',
                'period'
            ],
            parameters=parameters
        )

        detector = str(parameters['det_f'])
        if detector == 'OFF':
            no_of_values = random.randint(10000, 632891)
        else:
            no_of_values = int(parameters['no_val_f'])

        tracemode = str(parameters['tracemode_f'])
        interval = int(parameters['interval'])
        period = float(parameters['period'])
        ip_addr = str(parameters['ip_addr_f'])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            sweep_time = 500
            reference = int(random.randint(1000, 2000)) + 107
            attenuator = float(random.randint(100, 200))
            result = (', '.join([str(random.randint(-120, -80)) for k in range(no_of_values)]).strip("\r\n\t").split(','))

            yield {
                'time':       start_time,
                'result':     result,
                'sweep_time': float(sweep_time),
                'attenuator': attenuator,
                'reference':  reference
            }

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
