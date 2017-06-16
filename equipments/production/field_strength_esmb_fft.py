from equipments.equipment_base import *
import time


@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):

    def config(self, parameters):
        self.check_parameters(["frequency_f", "ip_addr_f", "port_f", "det_f", "meas_time_f", "bw_f", "dem_f",
                               "divider_f"], parameters)

        frequency = float(parameters['frequency_f'])
        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        meas_time = float(parameters['meas_time_f'])
        bw = float(parameters['bw_f'])
        dem = str(parameters['dem_f'])
        det = str(parameters['det_f'])
        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                            write_termination='\n', read_termination='\n')

        self.write_instance('FREQ ' + str(frequency) + ' HZ')
        self.write_instance('BAND ' + str(bw) + ' Hz')
        self.write_instance('INP:ATT:MODE AUTO')
        self.write_instance('MEAS:TIME ' + str(meas_time) + ' ms')
        self.write_instance('DET ' + det)
        self.write_instance('DEM ' + dem)
        self.write_instance('*TRG')
        self.write_instance('INP:ATT:AUTO ON')
        time.sleep(0.5)

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                                write_termination='\n', read_termination='\n')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            measurement = self.query_instance('SENS:DATA?')

            yield dict(time=start_time, result=measurement)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

