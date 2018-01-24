from equipments.equipment_base import Equipment, kernel
import time


@kernel.service_decorator('gps_request_eq')
class EquipmentGPSRequest(Equipment):

    def config(self, parameters):

        print('gps coordinates'+str('$GPRMC,161403.00,A,4722.84,N,01852.64,E,0.0,0.0,040118,0.0,E*56'))

    def measure(self, parameters):
        print('gps during measure')

        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)
        '''
        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:


        '''
        print('read from gps')

        interval=1
        period=10

        for x in range(0, int(interval / period)):
            start_time = time.time()

            measurement = '$GPRMC,161403.00,A,4722.84,N,01852.64,E,0.0,0.0,040118,0.0,E*56'

            print('coordinate'+str(measurement))

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
