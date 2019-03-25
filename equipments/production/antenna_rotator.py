from equipments.equipment_base import *
import time
from visa import constants

current_kernel = app.kernel()


@kernel.service_decorator('antenna_rotator_eq')
class EquipmentAntennaROTATOR(Equipment):
    current_kernel.app.logger.info('Antenna rotator config running.')

    def config(self, parameters):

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

        print('actual parity:' + str(self.instance.parity))

        set_pos = float(set_pos) / 1.208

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

        time.sleep(0.5)

        print('rot conf process finished with position:'+str(act_pos))

    def measure(self, parameters):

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

        # itt miert kell ujra megnyitni a resource manager t?????????
        if self.instance is None:
            self.instance = self.resource_manager.open_resource(port + '::INSTR', read_termination='\r\n',
                                                                write_termination='\r\n')

            self.instance.baud_rate = 9600
            self.instance.data_bits = 8
            self.instance.timeout = 20000

            self.instance.parity = constants.Parity.none

        # ez a ciklus ide mar minek ha fentebb beallt az irany?????? beallitja az iranyt es itt meg var ennyit????
        for x in range(0, int(interval / period)):
            start_time = time.time()

            act_pos = self.query_instance('C')

            #print('actual position:' + str(act_pos))

            measurement = act_pos.split("=")[1]

            measurement = str(float(measurement) * 1.208)

            yield dict(time=start_time, result=measurement)

            #print('ant rot single result:' + str(measurement))

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
