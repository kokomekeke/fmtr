import datetime

from equipments.equipment_base import *
import time
from pyvisa import constants
#from app.common import AddressPeel as peel



@kernel.service_decorator('field_strength_ek_eq')
class EquipmentFieldStrengthEK(Equipment):

    def config(self, parameters):
        self.check_parameters([
            "frequency_f",
            "meas_time_f",
            "bw_f",
            "dem_f",
            "serial_args",
            "port_f"
        ], parameters)

        frequency = int(parameters['frequency_f'])
        meas_time = float(parameters['meas_time_f'])
        bw = int(parameters['bw_f'])
        dem = str(parameters['dem_f'])

        try:
            serial_args=str(parameters['serial_args']).split('::')
        except:
            serial_args=str(parameters['serial_args'])
        print('serial args:'+str(serial_args))

        serial_parameters=['BAUDRATE', 'PARITY', 'BITS', 'STOP', 'FLWCNT']
        ordered_args = [None]*len(serial_parameters)
        for i_req in range(0,len(serial_parameters), 1):
            i_given=0
            while i_given<len(serial_args):
            #for i_given in range(0, len(serial_args), 1):
                if str(serial_parameters[i_req])==str(serial_args[i_given].split(':')[0]):

                    ordered_args[i_req]=str(serial_args[i_given]).split(':')[1]
                    break
                i_given+=1

        # communication config

        print('ordered args:' + str(ordered_args))
        # TODO ez is itt jol be van hegesztve ide, miert nem a parameterekbol vesszuk?
        try:
            self.baud_rate = int(ordered_args[0])
        except:
            self.baud_rate=9600
        self.parity_value = ordered_args[1]
        try:
            self.data_bits = int(ordered_args[2])
        except:
            self.data_bits=8


        port=str(parameters['port_f'])

        visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
        print('res addr:' + str(visa_resource_address))
        self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r',
                                                            write_termination='\r\n')

        # basic config for communication
        self.instance.baud_rate = self.baud_rate
        self.instance.data_bits = self.data_bits
        self.instance.timeout = 20000

        # parity setting
        # it can be "even" "odd" "none"
        if self.parity_value == "ODD":
            self.instance.parity = constants.Parity.odd

        if self.parity_value == "None":
            self.instance.parity = constants.Parity.none

        if self.parity_value == "EVEN":
            self.instance.parity = constants.Parity.even

        # set to AGC to setup the measured level
        self.write_instance('A00R0')
        # print('erre atall'+str(self.query_instance('A00R?')))

        print('ek frei:' + str(frequency))
        self.write_instance('A00F' + str(frequency))
        # try:
        #     print('eq freq', self.query_instance(('A00F?')))
        # except IOError:
        #     print("error in querying instance")
        # itt miert irjuk ki ujra az AGC modot?
        self.write_instance('A00R0')
        self.write_instance('A00DWC' + str(meas_time))
        # ezt a szunetet miert irjuk ki? nem okoz ez valami ismeretlen parancs valaszt?
        self.write_instance(" ")

        # set demodulation mode
        if dem == "AM":
            self.instance.write('A00I1')
        if dem == "CW":
            self.instance.write('A00I5')
        if dem == "LSB":
            self.instance.write('A00I3')
        if dem == "USB":
            self.instance.write('A00I2')

        """ Itt állítjuk be a sávszéleséget. """
        self.write_instance('A00W' + str(bw))

        # itt harmadszor irjuk ki az AGC modot, tenyleg kell ennyiszer?
        self.instance.write('A00R0')  # set the receiver to AGC

        print('EK895REC: start the measurement')
        # start the measurement
        self.write_instance('A00STC')
        self.write_instance('ACO')
        '''
        while (1):
            try:
                self.compensation_level = (self.query_instance('A00L?'))
                print(self.compensation_level)
                if self.compensation_level.strip('\n')[1] == 'P0':
                    self.compensation_level = (self.query_instance('A00L?'))
                elif self.compensation_level.strip('\n')[1] == 'P1':
                    self.compensation_level = (self.query_instance('A00L?'))
                else:
                    break
            except Exception as ex:
                #print('error a rendszerben')
                self.logger.error("EK Field strength error occured during the serial communication"+str(ex))
            time.sleep(1)

        print('measures level ek' + str(self.compensation_level))
        '''
        self.compensation_level = str(self.instance.query('A00L?'))

        measurement = str(self.compensation_level).strip('\nL')
        print('ez a dgc szintje' + measurement)

        # measurement=10
        self.instance.write('A00R2')  # set to DGC

        if int(measurement) < 20:
            self.instance.write('A00D' + str(99))
        if int(measurement) < 40 and int(measurement) >= 20:
            self.instance.write('A00D' + str(80))
        if int(measurement) < 60 and int(measurement) >= 40:
            self.instance.write('A00D' + str(60))
        if int(measurement) < 80 and int(measurement) >= 60:
            self.instance.write('A00D' + str(40))
        if int(measurement) >= 80:
            self.instance.write('A00D00')

        # ezek nincsennek a sim/yaml ben definialva....
        # print('actual mode:'+str(self.query_instance('A00R?')))
        # print('erosites' + str(self.query_instance('A00D?')))

    def measure(self, parameters):

        print('begin ek measure')

        self.check_parameters(["frequency_f", "meas_time_f", "bw_f", "dem_f", "port_f", "interval", "period"],
                              parameters)

        print('begin ek measure after check')
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        print('ek measure port:' + str(port))
        port = str(parameters['port_f'])
        #port='ASRL/dev/ttyS1' #TODO ez mukodik a deployment gepen
        # port = 'ASRL1'  # TODO ez mukodik sim/yaml el windows ban




        if self.instance is None:
            peel_proc = peel(port)
            port = peel_proc.addr_peel()
            visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
            self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r',
                                                                write_termination='\r\n')

        # basic config for communication
        self.instance.baud_rate = self.baud_rate
        self.instance.data_bits = self.data_bits
        self.instance.timeout = 200000

        # parity setting
        # it can be "even" "odd" "none"

        if self.parity_value == "ODD":
            self.instance.parity = constants.Parity.odd

        if self.parity_value == "None":
            self.instance.parity = constants.Parity.none

        if self.parity_value == "Even":
            self.instance.parity = constants.Parity.even

        measurement = self.query_instance('A00L?')
        print('unstripped result:' + str(measurement))

        for x in range(0, int(interval / period)):
            _start = datetime.datetime.now()
            start_time = time.time()
            _start2 = datetime.datetime.now()
            measurement = 'D'
            while measurement[0] == 'D':

                measurement = self.query_instance('A00L?')
                print('unstripped result:' + str(measurement))
                print('query_instance', datetime.datetime.now() - _start2)
                print(measurement)
                try:
                    #conversion check
                    measurement = int(str(measurement).strip('\nL'))
                    #print("ek measurement send to:" + str(measurement))
                    measurement=str(measurement)
                    yield dict(time=start_time, result=(measurement), amp_k_fact=0)
                except:
                    app.kernel().app.logger.warning("Occured a DATA fault in ek fs production")

            print('xxx', datetime.datetime.now() - _start)

            end_time = time.time()
            sl = period - (end_time - start_time)
            print('ek period delay', sl)
            if sl > 0:
                time.sleep(sl)
