from equipments.equipment_base import *
import time
from visa import constants
from app.models import GlobalVar
from threading import *
event_rotator=Event()
event_rotator.set()

current_kernel = app.kernel()


@kernel.service_decorator('antenna_rotator_eq')
class EquipmentAntennaROTATOR(Equipment):
    current_kernel.app.logger.info('Antenna rotator config running.')


    def setting_calibrated(self, parameters):
        event_rotator.wait(400)
        event_rotator.clear()
        #it can be use only for general measurements
        #calibration required before

        '''
        print('config ant rot with this params:'+str(parameters))
        self.check_parameters([
            "port_rotator_f",
            "set_pos_f"
        ], parameters)
        '''

        port = str(parameters['port_rotator_f'])
        set_pos = float(parameters['set_pos_f'])


        print('act port yaesu:'+str(port))
        #port = 'ASRL/dev/ttyS0'  # TODO don't work in pyvisa sim backend
        #port='ASRL4'
        visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
        print('act visa addr:'+str(visa_resource_address))
        #visa_resource_address='ASRL/dev/ttyS0::INSTR'
        self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r\n',
                                                            write_termination='\r\n')


        self.instance.baud_rate = 9600
        self.instance.data_bits = 8
        self.instance.timeout = 20000

        self.instance.parity = constants.Parity.none

        print('actual parity:' + str(self.instance.parity))

        self.rotator_coeff = float(GlobalVar.get(key='rotator_coeff').value)
        self.rotator_start = float(GlobalVar.get(key='rotator_start').value) #offset deg (relative to 0 deg)

        set_pos = (float(set_pos) / self.rotator_coeff)+float(self.rotator_start)

        pos_format = str("{0:0=3d}".format(int(set_pos)))

        print('pos formatted:' + str(pos_format))

        # print(instance.write("M320"))

        self.write_instance('X4') #set speed to max

        self.write_instance('M' + str(pos_format))

        print('turnable pos:' + str(pos_format))

        # query the actual position


        while (1):
            try:
                act_pos = self.query_instance('C')

                #print('actual position:' + str(act_pos))
                actual_rel = int(act_pos.split("=")[1])
                break
            except IndexError:
                print('indexerror')

        # decide to which direction to start the rotator, it is neccessary to avoid the overlapping
        if (actual_rel >= int(set_pos)):
            self.write_instance('L')  # begin the rotation to left
            while actual_rel > int(set_pos):
                act_pos = self.query_instance('C')
                actual_rel = int(act_pos.split("=")[1])
                measurement = str(float(actual_rel) * self.rotator_coeff)
                # yield dict(time=start_time, result=measurement)
                #print('act L:' + str(actual_rel))
            self.write_instance('S')

        else:
            self.write_instance('R')  # begin the rotation to right
            while actual_rel < int(set_pos):
                act_pos = self.query_instance('C')
                actual_rel = int(act_pos.split("=")[1])
                measurement = str(float(actual_rel) * self.rotator_coeff)

                # yield dict(time=start_time, result=measurement)
                #print('act R:' + str(actual_rel))
            self.write_instance('S')

        time.sleep(0.5)

        print('rot conf process finished with position:'+str(act_pos))

    def config(self, parameters):
        event_rotator.wait(400)
        event_rotator.clear()
        #this function is corresponding to the configuration of calibration process

        print("yaesu conf routine")
        '''
        print('config ant rot with this params:'+str(parameters))
        self.check_parameters([
            "port_rotator_f",
            "set_pos_f"
        ], parameters)
        '''

        port = str(parameters['port_rotator_f'])
        set_pos = float(parameters['set_pos_f'])


        print('act port yaesu:'+str(port))
        #port = 'ASRL/dev/ttyS0'  # TODO don't work in pyvisa sim backend
        #port='ASRL4'
        visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
        print('act visa addr:'+str(visa_resource_address))
        #visa_resource_address='ASRL/dev/ttyS0::INSTR'
        self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r\n',
                                                            write_termination='\r\n')


        self.instance.baud_rate = 9600
        self.instance.data_bits = 8
        self.instance.timeout = 20000

        self.instance.parity = constants.Parity.none
        '''
        print('actual parity:' + str(self.instance.parity))

        set_pos = float(set_pos) / self.rotator_coeff

        pos_format = str("{0:0=3d}".format(int(set_pos)))

        print('pos formatted:' + str(pos_format))

        # print(instance.write("M320"))

        self.write_instance('X4') #set speed to max

        self.write_instance('M' + str(pos_format))

        print('turnable pos:' + str(pos_format))

        # query the actual position


        while (1):
            try:
                act_pos = self.query_instance('C')

                #print('actual position:' + str(act_pos))
                actual_rel = int(act_pos.split("=")[1])
                break
            except IndexError:
                print('indexerror')

        # decide to which direction to start the rotator, it is neccessary to avoid the overlapping
        if (actual_rel >= int(set_pos)):
            self.write_instance('L')  # begin the rotation to left
            while actual_rel > int(set_pos):
                act_pos = self.query_instance('C')
                actual_rel = int(act_pos.split("=")[1])
                measurement = str(float(actual_rel) * 1.208)
                # yield dict(time=start_time, result=measurement)
                #print('act L:' + str(actual_rel))
            self.write_instance('S')

        else:
            self.write_instance('R')  # begin the rotation to right
            while actual_rel < int(set_pos):
                act_pos = self.query_instance('C')
                actual_rel = int(act_pos.split("=")[1])
                measurement = str(float(actual_rel) * 1.208)

                # yield dict(time=start_time, result=measurement)
                #print('act R:' + str(actual_rel))
            self.write_instance('S')
        '''

        time.sleep(0.5)


    def measure(self, parameters):
        # if it not sense anything from the motion point in 20 seconds the calcibration will be finished
        # the result saved into a global variable "rotator_coeff"
        #only requeired for calibration
        #calibration steps;
        #1 before the calibration set the antenna in 0 deg
        #2 start calibration with turn the rotator
        #3 after 2 sec unchanging the calibration will be finished
        #4 substitute the start pos from the end pos and get a ratio number

        print("yaesu meas routine")

        self.check_parameters([
            "port_rotator_f",
            "interval",
            "period"
        ], parameters)

        port = str(parameters['port_rotator_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        # port = 'ASRL/dev/ttyS0'  # TODO don't work in pyvisa sim backend
        # port='ASRL4'

        # itt miert kell ujra megnyitni a resource manager
        if self.instance is None:
            self.instance = self.resource_manager.open_resource(port + '::INSTR', read_termination='\r\n',
                                                                write_termination='\r\n')

            self.instance.baud_rate = 9600
            self.instance.data_bits = 8
            self.instance.timeout = 20000

            self.instance.parity = constants.Parity.none

        print("yaesu conf routine")
        '''
        print('config ant rot with this params:'+str(parameters))
        self.check_parameters([
            "port_rotator_f",
            "set_pos_f"
        ], parameters)
        '''

        port = str(parameters['port_rotator_f'])
        set_pos = float(parameters['set_pos_f'])

        print('act port yaesu:' + str(port))
        # port = 'ASRL/dev/ttyS0'  # TODO don't work in pyvisa sim backend
        # port='ASRL4'
        visa_resource_address = self.resolve_serial_address_platform_independent(address_part=port)
        print('act visa addr:' + str(visa_resource_address))
        # visa_resource_address='ASRL/dev/ttyS0::INSTR'
        self.instance = self.resource_manager.open_resource(visa_resource_address, read_termination='\r\n',
                                                            write_termination='\r\n')

        self.instance.baud_rate = 9600
        self.instance.data_bits = 8
        self.instance.timeout = 20000

        self.instance.parity = constants.Parity.none

        '''
        print('actual parity:' + str(self.instance.parity))

        set_pos = float(set_pos) / 1.208

        pos_format = str("{0:0=3d}".format(int(set_pos)))

        print('pos formatted:' + str(pos_format))

        # print(instance.write("M320"))

        self.write_instance('X3')  # set speed to 3

        self.write_instance('M' + str(pos_format))

        print('turnable pos:' + str(pos_format))

        # query the actual position   

        while (1):
            try:
                act_pos = self.query_instance('C')

                # print('actual position:' + str(act_pos))
                actual_rel = int(act_pos.split("=")[1])
                break
            except IndexError:
                print('indexerror')
        '''
        start_time=time.time()
        begin_pos = (self.query_instance('C'))
        begin_formatted = int(begin_pos.split("=")[1])
        time.sleep(interval)
        end_pos = (self.query_instance('C'))
        end_formatted = int(end_pos.split("=")[1])

        rotator_coeff=(end_formatted-begin_formatted)/360
        #rotator_coeff=1.208

        yield dict(time=start_time, result=str(rotator_coeff), rotator_coeff=rotator_coeff, rotator_start=begin_formatted)


    def release_rotator(self):
        #release rotator from lock
        event_rotator.set()

