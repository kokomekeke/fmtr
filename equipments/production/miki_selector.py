from equipments.equipment_base import *
import time
from threading import *
from threading import BoundedSemaphore
lock_miki=BoundedSemaphore()
#event_threading=threading.Event()
#event_threading.set()

@kernel.service_decorator('miki_selector_eq')
class EquipmentMikiSELECTOR(Equipment):
    def __init__(self) -> None:
        super().__init__()

    def config(self, parameters):
        print('CURR MIKI reserv BEFORE LOCK:'+str(lock_miki))

        #TODO try to using semaphores for mutex
        lock_miki.acquire()

        print('GET into miki set OVER LOCK:'+str(lock_miki))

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
            '[%s] miki config params: %s' % (fmeter.get_kernel().environment, str(parameters['ant_addr_first_f'])))

        ip_addr = str(parameters['gpib_addr_miki_f'])

        ant_addr_first = str(parameters['ant_addr_first_f'])


        inst_addr_first = str(parameters['inst_addr_first_f'])


        self.instance = self.resource_manager.open_resource(ip_addr, read_termination='\n',
                                                            write_termination='\n', use_eoi=True)
        self.logger.debug('[%s] addressing %s' % (fmeter.get_kernel().environment, str(ant_addr_first)))


        #delete all levels

        #time.sleep(2)
        self.write_instance('000\n200\n400\n'+str(ant_addr_first) + str(inst_addr_first)+'\n')
        time.sleep(2)
        '''
        #self.write_instance(0x0d)
        #time.sleep(2)
        self.write_instance('200')
        time.sleep(1)
        #self.write_instance(0x0d)
        #time.sleep(2)
        self.write_instance('400')
        time.sleep(1)
        #self.write_instance(0x0d)
        #time.sleep(2)
        #self.write_instance('303\n')
        '''
        self.write_instance(str(ant_addr_first) + str(inst_addr_first)+'\n') #SEND THE ADDRESS AGAIN TO MIKI
        time.sleep(2)
        self.write_instance(str(ant_addr_first) + str(inst_addr_first) + '\n')  # SEND THE ADDRESS AGAIN TO MIKI
        #self.write_instance(0x0d)
        print('inst addr in miki: ' + str(ant_addr_first) + str(inst_addr_first))


    def measure(self, parameters):


        self.check_parameters([
            "interval"
            "period"
        ], parameters)

        ip_addr = str(parameters['gpib_addr_miki_f'])
        ant_addr = str(parameters['ant_addr_first_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource(ip_addr, read_termination='\n',
                                                            write_termination='\n', use_eoi=True)


        for x in range(0, int(interval / period)):
            start_time = time.time()

            self.logger.debug("[%s] ant setting is running" % fmeter.get_kernel().environment)

            self.logger.debug('address:' + str(ant_addr))
            measurement = str(ant_addr)

            # self.write_instance(str(ant_addr))

            yield dict(time=start_time, result=measurement)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        lock_miki.release()


    def release_miki(self):
        lock_miki.release()

        print('CURR miki released:' + str(lock_miki))