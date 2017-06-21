from equipments.equipment_base import *
import time
import random

@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):

    def config(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f'], parameters)
        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f'], parameters)

        interval = 10000
        period = 1000

        for x in range(0, int(interval / period)):
            start_time = time.time()

            yield dict(result=(', '.join([str(random.randint(-140, 0)) for k in range(1000)])))

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

