from equipments.equipment_base import *
import time


@kernel.service_decorator('miki_selector_eq')
class EquipmentMikiSELECTOR(Equipment):

    def config(self, parameters):
        self.check_parameters([

            "ip_addr_f",
            "ant_addr_f"
        ], parameters)

        print('miki config params:'+str(parameters['ant_addr_f']))

        ip_addr = str(parameters['ip_addr_f'])
        ant_addr = str(parameters['ant_addr_f'])
        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr+ '::INSTR',
                                                            write_termination='\n', read_termination='\n')
        print('addressing' + str(ant_addr))

        time.sleep(0.5)

    def measure(self, parameters):
        self.check_parameters([
            "ip_addr_f",
            "interval",
            "ant_addr_f",
            "period"
        ], parameters)

        ip_addr = str(parameters['ip_addr_f'])
        ant_addr = str(parameters['ant_addr_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::INSTR',
                                                                write_termination='\n', read_termination='\n')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            print("ant setting is running")

            print('address:'+str(ant_addr))
            measurement=str(ant_addr)

            self.write_instance(str(ant_addr))

            yield dict(time=start_time, result=measurement)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

