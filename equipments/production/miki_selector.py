from equipments.equipment_base import *
import time


@kernel.service_decorator('miki_selector_eq')
class EquipmentMikiSELECTOR(Equipment):

    def __init__(self) -> None:
        super().__init__()

    def config(self, parameters):
        super().config(parameters)
        '''
        self.check_parameters([

            "gpib_addr_miki_f",
            "ant_addr_first_f",
            "ant_addr_second_f",
            "ant_addr_third_f",
            "inst_addr_first_f",
            "inst_addr_second_f",
            "inst_addr_third_f"

        ], parameters)
        '''
        self.cancel = '400'  # third level cancel
        # self.cancel='200'  #second level cancel
        # self.cancel='000'  #first level cancel

        self.logger.debug(
            '[%s] miki config params: %s' % (app.kernel().environment, str(parameters['ant_addr_first_f'])))

        ip_addr = str(parameters['gpib_addr_miki_f'])
    
        ant_addr_first = str(parameters['ant_addr_first_f'])
        ant_addr_second = str(parameters['ant_addr_second_f'])
        ant_addr_third = str(parameters['ant_addr_third_f'])

        inst_addr_first = str(parameters['inst_addr_first_f'])
        inst_addr_second = str(parameters['inst_addr_second_f'])
        inst_addr_third = str(parameters['inst_addr_third_f'])

        self.instance = self.resource_manager.open_resource('GPIB0::' + ip_addr + '::INSTR', read_termination='\n',
                                                            write_termination='\n')
        self.logger.debug('[%s] addressing %s' % (app.kernel().environment, str(ant_addr_first)))

        self.write_instance('000')

        time.sleep(0.2)
        self.write_instance('200')
        time.sleep(0.2)
        self.write_instance('400')

        time.sleep(1)

        self.write_instance(str(ant_addr_first) + str(inst_addr_first))

        time.sleep(0.5)

        self.write_instance(str(ant_addr_second) + str(inst_addr_second))

        time.sleep(0.5)

        print('inst addr:' + str(ant_addr_first) + str(inst_addr_first))
        print('inst addr2:' + str(ant_addr_second) + str(inst_addr_second))
        print('inst addr3:' + str(ant_addr_third) + str(inst_addr_third))

        self.write_instance(str(ant_addr_third) + str(inst_addr_third))

    def measure(self, parameters):

        self.check_parameters([
            "gpib_addr_miki_f",
            "interval",
            "ant_addr_first_f",
            "ant_addr_first_f",
            "ant_addr_first_f",
            "inst_addr_first_f",
            "inst_addr_first_f",
            "inst_addr_first_f",
            "period"
        ], parameters)

        ip_addr = str(parameters['gpib_addr_miki_f'])
        ant_addr = str(parameters['ant_addr_first_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB0::' + ip_addr + '::INSTR')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            self.logger.debug("[%s] ant setting is running" % app.kernel().environment)

            self.logger.debug('address:' + str(ant_addr))
            measurement = str(ant_addr)

            # self.write_instance(str(ant_addr))

            yield dict(time=start_time, result=measurement)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
