from pymodbus3.client.common import ModbusClientMixin
from pymodbus3.pdu import ModbusResponse

from equipments.equipment_base import *
import time
from fmeter.common import AddressPeel as peel

current_kernel = fmeter.get_kernel()


class ModbusMockResponse(ModbusResponse):
    def __init__(self, bits, **kwargs):
        super().__init__(**kwargs)
        self.bits = bits


class MockModbusClient(ModbusClientMixin):
    def __init__(self, ip_addr) -> None:
        super().__init__()
        self.ip_addr = ip_addr

    def execute(self, request):
        fmeter.get_kernel().app.logger.warning('modbus-client on %s execute %s' % (self.ip_addr, request))
        return ModbusMockResponse(bits=[1, 0, 1, 0])

    def close(self):
        fmeter.get_kernel().app.logger.warning('disconnect modbus-client %s' % self.ip_addr)


@kernel.service_decorator('adam_relay_eq')
class EquipmentAdamRELAY(Equipment):
    def config(self, parameters):
        print("config adam:")
        current_kernel.app.logger.info('Adam config running.')
        '''
        self.check_parameters([
            "ip_addr_adam_f",
            "port_adam_f",
            "ant_addr_f"
        ], parameters)
        '''
        #TODO use peel methods

        visa_addr = str(parameters['ip_addr_adam_f'])

        #port = str(parameters['port_adam_f'])
        peel_proc = peel(visa_addr)
        ip_addr = peel_proc.addr_peel()
        port=peel_proc.get_ip_port()

        ant_addr = float(parameters['ant_addr_f'])
        print('port:' + str(port))
        print('selectable antenna:' + str(ant_addr))

        client = self.create_modbus_client(ip_addr)

        binaddr = ("{0:{fill}8b}".format(int(ant_addr), fill='0'))
        print(binaddr)
        print('addr bin' + str(binaddr[7]))

        client.write_coil(16, int(binaddr[7]))
        client.write_coil(17, int(binaddr[6]))
        client.write_coil(18, int(binaddr[5]))

        client.close()

        print('addressing adam' + str(ip_addr))

    def measure(self, parameters):
        self.check_parameters([
            "ip_addr_adam_f",
            "port_adam_f",
            "interval",
            "period"
        ], parameters)

        visa_addr = str(parameters['ip_addr_adam_f'])

        # port = str(parameters['port_adam_f'])
        peel_proc = peel(visa_addr)
        ip_addr = peel_proc.addr_peel()
        port = peel_proc.get_ip_port()
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        for x in range(0, int(interval / period)):
            start_time = time.time()

            client = self.create_modbus_client(ip_addr)

            response = client.read_coils(16, 18)

            setted = 0
            for i in range(0, 3):
                resp_bin = (int(response.bits[i]))
                setted = setted + ((2 ** i) * resp_bin)

            client.close()
            print("res from adam:" + str(setted))

            yield dict(time=start_time, result=str(setted), amp_k_fact=0)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

    def create_modbus_client(self, ip_addr):
        if fmeter.get_kernel().app.config['SIMULATE_MODBUS']:
            return MockModbusClient(ip_addr)
        else:
            from pymodbus3.client.sync import ModbusTcpClient
            return ModbusTcpClient(ip_addr)