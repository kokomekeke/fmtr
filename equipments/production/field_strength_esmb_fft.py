from equipments.equipment_base import *
from pyvisa import  constants


@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):
    count = 0
    values = []
    sums = []
    k_fact = 0
    start_freq = 0
    freq_step = 0
    no_val = 0

    def config(self, parameters):
        self.count = 0
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f', 'k_factor'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_time = float(parameters['avg_time_f'])
        avg_mode = str(parameters['avg_mode_f'])
        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.start_freq = float(parameters['start_f'])
        span = float(parameters['span_f'])
        self.freq_step = span / self.no_val

        self.values = [None] * self.no_val
        self.sums = [0] * self.no_val

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        self.instance.timeout = 20000000

        self.write_instance('UNITVAL 10')
        self.write_instance('STOP/C')
        self.write_instance('MSPECTRM')
        self.write_instance('LINFRES')

        self.write_instance('STRFHZ ' + str(start_freq))
        self.write_instance('STPFHZ ' + str(stop_freq))

        # SRQ settings is required to get the status information from the instrument
        self.write_instance('MSK 251\nCES\nCSB\nSRQ 1')

        # NINCS AVG, nekünk kell átlagolni
        # self.write_instance('AVGNO ' + str(avg_time))
        # self.write_instance(avg_mode)

        # avg process setting
        # self.write_instance('AVGNORML')

        # def handle_event(session, event_type, context, user_handle):
            # print(session, event_type, context, user_handle)

        # self.instance.install_handler(constants.VI_EVENT_SERVICE_REQ, handle_event)

        # self.instance.enable_event(constants.VI_EVENT_SERVICE_REQ, constants.VI_HNDLR)

        self.write_instance('START')  # it will start the averaging method

    def measure(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f', 'k_factor'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        start = datetime.datetime.now().timestamp()
        while datetime.datetime.now().timestamp() - start < int(parameters['avg_time_f']):
            trac = self.query_instance('REQDT')
            trac = trac.split(' ')
            # print('trac', trac)

            spectrum = trac[1].strip('\r\n')
            # print('s1', spectrum)
            spectrum = spectrum.split(",")
            # print('s2', spectrum)

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum)
            else:
                self.average_maxhold(spectrum)

            # TODO obw számítás, polinomiálás
            obw = self.calculate_obw()

            yield dict(result=self.values, obw=obw)

            # inst.wait_on_event(constants.VI_EVENT_SERVICE_REQ, 1000)
            # if inst.stb & 0x40:
            # inst.wait_for_srq()

    def average_linear(self, spectrum):
        print(spectrum)
        print(len(spectrum))
        print(len(self.values))
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None:
                self.values[i] = v
            else:
                self.sums[i] += v
                self.values[i] = self.sums[i] / self.count

    def average_maxhold(self, spectrum):
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None or v > float(self.values[i]):
                self.values[i] = v

    def calculate_obw(self):
        obw = [None] * self.no_val
        act_freq = self.start_freq
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 107
            level_dbm = level + 13
            # level_dbm=str(level_dbm)
            level_dbuvm = level_dbuv + self.k_fact
            # level = str(level_dbuvm)
            # act_freq_str = str(act_freq / 1000000)
            act_freq = act_freq + self.freq_step

            obw[i] = level_dbm

            # if i == (int(no_of_values) - 1):
            #     # freq_str = freq_str + act_freq_str
            #     trac = trac + level
            #     trac_obw=trac_obw+level_dbm
            # else:
            #     freq_str = freq_str + act_freq_str + ','
            #     trac = trac + level + ','
            #     trac_obw = trac_obw + level_dbm+','

        obw_sum = 0
        for i, v in enumerate(self.values):
            obw_value_mw = 10 ** (obw[i] / 10)  # we ignored the maximum shift, and the result will be the power in mW
            obw_sum += obw_value_mw  # the result is the sum power on the observed band

        print('obw sum', obw_sum)

        pass