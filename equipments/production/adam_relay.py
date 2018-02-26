from equipments.equipment_base import *
import time
from pymodbus3.client.sync import ModbusTcpClient



@kernel.service_decorator('adam_relay_eq')
class EquipmentAdamRELAY(Equipment):

    def config(self, parameters):
        print("config adam:")
        self.check_parameters([
            "ip_addr_f",
            "port_f",
            "ant_addr_f"
        ], parameters)

        client = ModbusTcpClient('127.0.0.1')
        client.write_coil(1, True)
        result = client.read_coils(1, 1)
        print
        result.bits[0]
        client.close()

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        meas_time = float(parameters['ant_addr_f'])
        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                            write_termination='\n', read_termination='\n')
        print('addressing' + str(ip_addr))


    def measure(self, parameters):
        self.check_parameters([
            "ip_addr_f",
            "port_f",
            "interval",
            "period"
        ], parameters)

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                                write_termination='\n', read_termination='\n')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            measurement = str(15)

            print("meas result from adam:"+str(measurement))

            amp_k_fact = 0

            yield dict(time=start_time, result=measurement, amp_k_fact=amp_k_fact)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
