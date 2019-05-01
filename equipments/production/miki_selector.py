from equipments.equipment_base import *
import time
from threading import *
lock_miki = threading.Lock()
event_miki=Event()
event_miki.set()


@kernel.service_decorator('miki_selector_eq')
class EquipmentMikiSELECTOR(Equipment):
    def __init__(self) -> None:
        super().__init__()

    def config(self, parameters):
        #print('CURR MIKI reserv:'+str(event_miki))

        #TODO try to using semaphores for mutex
        event_miki.wait()
        event_miki.clear()
        print('GET into miki set:'+str(event_miki))
        #lock_miki.acquire() #TODO release at the end of the measure
        #super().config(parameters)
        '''
        self.check_parameters([

            "gpib_addr_miki_f",
            "ant_addr_first_f",
            "inst_addr_first_f"

        ], parameters)
        '''
        self.cancel = '400'  # third level cancel
        # self.cancel='200'  #second level cancel
        # self.cancel='000'  #first level cancel

        self.logger.debug(
            '[%s] miki config params: %s' % (app.kernel().environment, str(parameters['ant_addr_first_f'])))

        ip_addr = str(parameters['gpib_addr_miki_f'])

        ant_addr_first = str(parameters['ant_addr_first_f'])


        inst_addr_first = str(parameters['inst_addr_first_f'])

        print('miki addr before:' + str(ip_addr))

        self.instance = self.resource_manager.open_resource(ip_addr, read_termination='\n',
                                                            write_termination='\n')
        self.logger.debug('[%s] addressing %s' % (app.kernel().environment, str(ant_addr_first)))

        print('miki addr:'+str(ip_addr))
        #delete all levels

        #time.sleep(2)
        self.write_instance('000')
        time.sleep(0.5)
        #self.write_instance(0x0d)
        #time.sleep(2)
        self.write_instance('200')
        time.sleep(0.5)
        #self.write_instance(0x0d)
        #time.sleep(2)
        self.write_instance('400')
        time.sleep(0.5)
        #self.write_instance(0x0d)
        #time.sleep(2)
        #self.write_instance('303\n')

        self.write_instance(str(ant_addr_first) + str(inst_addr_first))
        #self.write_instance(0x0d)
        #print('inst addr in miki: ' + str(ant_addr_first) + str(inst_addr_first))


    def measure(self, parameters):

        self.check_parameters([
            "gpib_addr_miki_f",
            "interval",
            "ant_addr_first_f",

            "inst_addr_first_f",

            "period"
        ], parameters)

        ip_addr = str(parameters['gpib_addr_miki_f'])
        ant_addr = str(parameters['ant_addr_first_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource(ip_addr)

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


    def release_miki(self):
        #TODO when an error occured release the miki
        #lock_miki.release()

        event_miki.set()
        print('CURR miki released:' + str(event_miki))