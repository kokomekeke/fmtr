from equipments.equipment_base import *
import time


@kernel.service_decorator('gps_request_eq')
class EquipmentGPSRequest(Equipment):

    def config(self, parameters):
        #self.check_parameters( "ip_addr_f", "port_f")

        #ip_addr = str(parameters['ip_addr_f'])
        #port = str(parameters['port_f'])
        ip_addr='10.0.1.4'
        port='1001'
        print("config gps")


        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                            write_termination='\r', read_termination='\r')

        print('gps coordinates'+str(self.instance.query('CCGPQ,RMC')))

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
        ip_addr='10.0.1.4'
        port='1001'
        interval=10
        period=1


        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                               write_termination='\r', read_termination='\r')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            gps_coordinates=self.query_instance('CCGPQ,RMC')
            measure_splitted = gps_coordinates.split(',')
            measure_result_n = measure_splitted[3]
            measure_result_e = measure_splitted[5]

            print('coordinate' + str(measure_result_n))
            print('coordinate' + str(measure_result_e))

            yield dict(time=start_time, result_n=str(measure_result_n), result_e=str(measure_result_e))


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

