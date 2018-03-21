from equipments.equipment_base import *
import time
from pymodbus3.client.sync import ModbusTcpClient

current_kernel = app.kernel()



@kernel.service_decorator('adam_relay_eq')
class EquipmentAdamRELAY(Equipment):

    def config(self, parameters):
        print("config adam:")
        current_kernel.app.logger.info('Adam config running.')
        self.check_parameters([
            "ip_addr_f",
            "port_f",
            "ant_addr_f"
        ], parameters)

        from pymodbus3.client.sync import ModbusTcpClient




        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        ant_addr = float(parameters['ant_addr_f'])
        print('port:'+str(port))
        print('selectable antenna:'+str(ant_addr))

        client = ModbusTcpClient(ip_addr)

        binaddr=("{0:{fill}8b}".format(int(ant_addr), fill='0'))
        print(binaddr)
        print('addr bin'+str(binaddr[7]))

        client.write_coil(16, int(binaddr[7]))
        client.write_coil(17, int(binaddr[6]))
        client.write_coil(18, int(binaddr[5]))


        client.close()

        print('addressing adam' + str(ip_addr))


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



        for x in range(0, int(interval / period)):
            start_time = time.time()


            client = ModbusTcpClient(ip_addr)

            response = client.read_coils(16, 18)

            setted=0
            for i in range(0, 3):
                resp_bin=(int(response.bits[i]))
                setted=setted+((2**i)*resp_bin)

            client.close()
            print("res from adam:"+str(setted))

            yield dict(time=start_time, result=str(setted), amp_k_fact=0)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
