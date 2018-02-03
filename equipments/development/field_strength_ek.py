from equipments.equipment_base import Equipment, kernel
import time
from pyvisa import constants
import random

@kernel.service_decorator('field_strength_ek_eq')
class EquipmentFieldStrengthEK(Equipment):
    def config(self, parameters):
        self.check_parameters(["frequency_f", "meas_time_f", "bw_f", "dem_f", "port_f"], parameters)

        frequency = float(parameters['frequency_f'])
        port = str(parameters['port_f'])
        meas_time = float(parameters['meas_time_f'])
        bw = float(parameters['bw_f'])
        dem = str(parameters['dem_f'])

        # communication config
        # port='ASRL3'
        baud_rate = 2400
        parity_value = 'odd'
        data_bits = 7

        # self.instance = self.resource_manager.open_resource(port+'::INSTR',
        #                                                     read_termination='\n',
        #                                                     write_termination='\n')

        # basic config for communication
        # self.instance.baud_rate = baud_rate
        # self.instance.data_bits = data_bits
        # self.instance.timeout = 20000

        # parity setting
        # it can be "even" "odd" "none"
        # if parity_value == "odd":
        #     self.instance.parity = constants.Parity.odd
        #
        # if parity_value == "none":
        #     self.instance.parity = constants.Parity.none
        #
        # if parity_value == "even":
        #     self.instance.parity = constants.Parity.even
        #
        # self.instance.write('A00F'+str(frequency) + '\nA00W' + str(bw/1000) + '\nA00R0\nA00DWC' + str(meas_time))
        #
        # # set demodulation mode
        # if dem == "AM":
        #     self.instance.write('A00l10000')
        # if dem == "CW":
        #     self.instance.write('A00l50000')
        # if dem == "LSB":
        #     self.instance.write('A00l30000')
        # if dem == "USB":
        #     self.instance.write('A00l20000')
        #
        # # start the measurement
        # self.instance.write('A00STC')
        # self.instance.write('ACO')
        #
        # # request the frequency results
        # print(self.instance.query('A00F?'))

    def measure(self, parameters):
        self.check_parameters(["frequency_f", "meas_time_f", "bw_f", "dem_f", "port_f", "interval", "period"], parameters)

        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        baud_rate = int(2400)
        parity_value = "odd"
        data_bits = int(7)

        # if self.instance is None:
        #     self.instance = self.resource_manager.open_resource(port + '::INSTR', read_termination='\n', write_termination='\n')
        #
        # # basic config for communication
        # self.instance.baud_rate = baud_rate
        # self.instance.data_bits = data_bits
        # self.instance.timeout = 200000
        #
        # # parity setting
        # # it can be "even" "odd" "none"
        # if parity_value == "odd":
        #     self.instance.parity = constants.Parity.odd
        #
        # if parity_value == "none":
        #     self.instance.parity = constants.Parity.none
        #
        # if parity_value == "even":
        #     self.instance.parity = constants.Parity.even

        for x in range(0, int(interval / period)):
            start_time = time.time()

            # measurement = self.query_instance('A00L?')
            # print(measurement)
            yield dict(time=start_time, result=str(random.randint(-1400, -800) / 10), amp_k_fact=0)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
