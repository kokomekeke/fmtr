from equipments.equipment_base import *
import time
import random

@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):

    def config(self, parameters):
        self.check_parameters(['ip_addr_f', 'port_f', 'freq_fft_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'span_f', 'window_f'], parameters)
        time.sleep(1)

    def measure(self, parameters):
        self.check_parameters(['ip_addr_f', 'port_f', 'freq_fft_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'span_f', 'window_f'], parameters)

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])

        yield dict(result=(', '.join([str(random.randint(-140, 0)) for k in range(1000)])))

