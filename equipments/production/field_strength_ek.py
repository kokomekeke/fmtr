import datetime

from equipments.equipment_base import *
import time
from pyvisa import constants
from app.common import AddressPeel as peel
from flask import current_app
from app.exceptions import CommunicationError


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

        try:
            self.baud_rate = int(ordered_args[0])
        except:
            self.baud_rate=9600
        try:
            self.parity_value = ordered_args[1]
        except:
            self.parity_value="None"
        try:
            self.data_bits = int(ordered_args[2])
        except:
            self.data_bits=8


        port=str(parameters['port_f'])


        visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
        print('res addr:' + str(visa_resource_address))
        try:
            self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r',
                                                                write_termination='\r\n')

            # basic config for communication
            self.instance.baud_rate = self.baud_rate
            self.instance.data_bits = self.data_bits
            self.instance.timeout = 2000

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

            i = 0
            while (i <= 100):
                try:
                    raw_level = str((self.instance.query('A00L?')))
                    print('raw level:' + str(raw_level))
                    raw_level.split()
                    self.compensation_level = raw_level.strip('\nL')
                    print('curr comp lev:' + str(self.compensation_level))
                    if raw_level == '\nP0' or raw_level == '\nP1':

                        self.logger.info('EK seral req fail')
                    elif i == 100:
                        self.compensation_level = 0
                        self.logger.info('EK seral req achieved lev')
                        break
                    else:
                        break
                except UnicodeDecodeError:
                    self.logger.info('EK serial problem')
                i += 1
                time.sleep(0.01)


            measurement = int(self.compensation_level)


            # print('ez a dgc szintje' + str(measurement))
            # measurement=10
            self.instance.write('A00R2')  # set to DGC

            self.instance.write('A00D' + str(int(measurement)-6))
        except CommunicationError:
            #current_app.set_instrument_state(slug="field_strength_ek", state=-1)
            self.logger.warning('EK-FS, occured error during the communication, in config')
            raise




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



        try:
            if self.instance is None:
                peel_proc = peel(port)
                port = peel_proc.addr_peel()
                visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
                self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r',
                                                                    write_termination='\r\n')

            # basic config for communication
            self.instance.baud_rate = self.baud_rate
            self.instance.data_bits = self.data_bits
            self.instance.timeout = 10000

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
        except CommunicationError:
            #current_app.set_instrument_state(slug="field_strength_ek", state=-1)
            self.logger.warning('EK-FS , occured error during the communication, in meas config')
            raise

        for x in range(0, int(interval / period)):
            _start = datetime.datetime.now()
            start_time = time.time()
            _start2 = datetime.datetime.now()

            try:
                i = 0
                while (i <= 100):
                    try:
                        raw_level = str((self.instance.query('A00L?')))
                        print('raw level:' + str(raw_level))
                        raw_level.split()
                        self.compensation_level = raw_level.strip('\nL')
                        print('curr comp lev:' + str(self.compensation_level))
                        if raw_level == '\nP0' or raw_level == '\nP1':

                            self.logger.info('EK seral req fail')
                        elif i == 100:
                            self.compensation_level = 0
                            self.logger.info('EK seral req achieved lev')
                            break
                        else:
                            break
                    except UnicodeDecodeError:
                        self.logger.info('EK serial problem')
                    i += 1
                    time.sleep(0.01)


                    #print("ek measurement send to:" + str(measurement))


                yield dict(time=start_time, result=(str(self.compensation_level)), amp_k_fact=0)
            except CommunicationError:
                #current_app.set_instrument_state(slug="field_strength_ek", state=-1)
                self.logger.warning('EK-FS, occured error during the communication, no meas data')
                raise


            end_time = time.time()
            sl = period - (end_time - start_time)
            print('ek period delay', sl)
            if sl > 0:
                time.sleep(sl)
