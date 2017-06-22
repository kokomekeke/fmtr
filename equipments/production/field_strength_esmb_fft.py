from equipments.equipment_base import *
from pyvisa import  constants


@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):

    def config(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_time = float(parameters['avg_time_f'])
        avg_mode = str(parameters['avg_mode_f'])
        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        self.instance.timeout = 20000000

        self.write_instance('STOP/C')
        self.write_instance('MSPECTRM')
        self.write_instance('LINFRES')

        self.write_instance('STRFHZ ' + str(start_freq))
        self.write_instance('STPFHZ ' + str(stop_freq))

        # SRQ settings is required to get the status information from the instrument

        self.write_instance('MSK 251\nCES\nCSB\nSRQ 1')
        # self.write_instance('CES')
        # self.write_instance('CSB')
        # self.write_instance('SRQ 1')

        self.write_instance('AVGNO ' + str(avg_time))
        self.write_instance(avg_mode)

        # avg process setting
        self.write_instance('AVGNORML')

        def handle_event(session, event_type, context, user_handle):
            print(session, event_type, context, user_handle)

        self.instance.install_handler(constants.VI_EVENT_SERVICE_REQ, handle_event)

        self.instance.enable_event(constants.VI_EVENT_SERVICE_REQ, constants.VI_HNDLR)

        self.write_instance('START')  # it will start the averaging method

    def measure(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        start_freq = float(parameters['start_f'])
        span = float(parameters['span_f'])
        no_val = int(parameters['no_val_f'])

        #if self.instance is None:
        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        for x in range(0,10):
            trac = self.query_instance('REQDT')
            trac = trac.split(' ')
            print('trac', trac)

            spectrum = trac[1]
            print('s1', spectrum)
            spectrum = spectrum.split(",")
            print('s2', spectrum)

            # act_freq = (float(start_freq))
            # freq_step = span / no_val

            stat = self.query_instance('REQER')
            print(stat)

            # inst.wait_on_event(constants.VI_EVENT_SERVICE_REQ, 1000)
            # if inst.stb & 0x40:
            # inst.wait_for_srq()
