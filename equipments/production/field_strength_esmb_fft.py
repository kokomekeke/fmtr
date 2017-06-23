from equipments.equipment_base import *
from pyvisa import  constants


@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):
    count = 0
    values = []
    sums = []
    k_fact = 0
    start_freq = 0
    stop_freq = 0
    freq_step = 0
    obw = 0
    no_val = 0
    freqs = []
    obw_data = dict()
    highest = dict()

    def config(self, parameters):
        self.count = 0
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f', 'k_factor', 'obw'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_time = float(parameters['avg_time_f'])
        avg_mode = str(parameters['avg_mode_f'])
        self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.center_freq = float(parameters['frequency_f'])
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq

        self.span = float(parameters['span_f'])
        self.freq_step = self.span / self.no_val
        self.obw = float(parameters['obw'])

        self.values = [None] * self.no_val
        self.freqs = [None] * self.no_val
        self.sums = [0] * self.no_val

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        self.instance.timeout = 20000000

        self.write_instance('UNITVAL 10')
        self.write_instance('STOP/C')
        self.write_instance('MSPECTRM')
        self.write_instance('LINFRES')

        self.write_instance('STRFHZ ' + str(self.start_freq))
        self.write_instance('STPFHZ ' + str(self.stop_freq))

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
            self.calculate_obw()
            self.calculate_highest_level()

            yield dict(result=self.values, freqs=self.freqs, obw_data=self.obw_data, highest=self.highest)

            # inst.wait_on_event(constants.VI_EVENT_SERVICE_REQ, 1000)
            # if inst.stb & 0x40:
            # inst.wait_for_srq()

    def average_linear(self, spectrum):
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

            obw[i] = level_dbm
            self.freqs[i] = act_freq

            act_freq = act_freq + self.freq_step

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

        border_value_mw = obw_sum * (((100 - self.obw) / 2) / 100)

        left_pow = 0.0
        i = 0
        left_freq = 0
        while left_pow < border_value_mw:
            left_value_dbm = obw[i]
            left_value_mw = 10 ** (left_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            left_pow += left_value_mw
            left_freq = self.start_freq + (i * self.freq_step)
            i += 1

        self.obw_data['left_freq'] = left_freq
        print('left freq', left_freq)

        # right frequency calculation
        right_pow = 0.0
        right_freq = 0
        i = self.no_val-1
        while right_pow < border_value_mw:
            right_value_dbm = obw[i]
            right_value_mw = 10 ** (right_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            right_pow += right_value_mw
            right_freq = self.stop_freq - ((self.no_val-1-i) * self.freq_step)
            i -= 1

        self.obw_data['right_freq'] = right_freq
        print('right_freq', right_freq)

        obw_band = right_freq - left_freq
        print('obw band', obw_band)

    def calculate_highest_level(self):
        # polinominal interpolation
        # calculate in dBuV
        # calculate the highest level
        trac_interpolation = self.values
        first_max_level = 0.0
        first_max_freq = 0
        start_freq_max = self.start_freq
        freq_step_max = self.freq_step
        i_max = 0

        for i, v in enumerate(trac_interpolation):
            if v >= first_max_level:
                first_max_level = v
                first_max_freq = start_freq_max + (i * freq_step_max)
                i_max = i

        i_max_second = 0
        # calculate the second highest level
        second_max_level = 0
        second_max_freq = 0
        if trac_interpolation[i_max - 1] >= trac_interpolation[i_max + 1]:
            i_max_second = i_max - 1
        else:
            i_max_second = i_max + 1

        second_max_level = float(trac_interpolation[i_max_second])
        second_max_freq = start_freq_max + (i_max_second * freq_step_max)

        if i_max_second > i_max:
            # polinominal interpolation
            x0 = (i_max - 1)
            x1 = i_max
            x2 = i_max_second
            x3 = (i_max_second + 1)

            # level values
            y0 = float(trac_interpolation[i_max - 1])
            y1 = float(trac_interpolation[i_max])
            y2 = float(trac_interpolation[i_max_second])
            y3 = float(trac_interpolation[i_max_second + 1])
            seek_start_freq = first_max_freq
        else:
            x0 = (i_max_second - 1)
            x1 = i_max_second
            x2 = i_max
            x3 = (i_max + 1)

            # level values
            y0 = float(trac_interpolation[i_max_second - 1])
            y1 = float(trac_interpolation[i_max_second])
            y2 = float(trac_interpolation[i_max])
            y3 = float(trac_interpolation[i_max + 1])
            seek_start_freq = second_max_freq

        f0 = float(((self.span / self.no_val) * x0) + self.start_freq)
        f1 = float(((self.span / self.no_val) * x1) + self.start_freq)
        f2 = float(((self.span / self.no_val) * x2) + self.start_freq)
        f3 = float(((self.span / self.no_val) * x3) + self.start_freq)

        seek_resolution = 100
        seek_level = 0
        seek_freq = 0
        for i in range(0, seek_resolution - 1):
            fx = seek_start_freq + (i * (freq_step_max / seek_resolution))

            # we need to use the Lagrange polynomal to calculate the coefficients of the polinomal equation p(x) = a_n x^n + a_{n-1} x^{n-1} + ... + a_2 x^2 + a_1 x + a_0
            # we use 3rd order polinom p(x) = a_3 x^3 + a_2 x^2 + a_1 x + a_0
            # Lagrange coefficients valid for a frequency point
            # between the two highest point we need to solve the equation more than one point

            L0x = ((fx - f1) * (fx - f2) * (fx - f3)) / ((f0 - f1) * (f0 - f2) * (f0 - f3))
            L1x = ((fx - f0) * (fx - f2) * (fx - f3)) / ((f1 - f0) * (f1 - f2) * (f1 - f3))
            L2x = ((fx - f0) * (fx - f1) * (fx - f3)) / ((f2 - f0) * (f2 - f1) * (f2 - f3))
            L3x = ((fx - f0) * (fx - f1) * (fx - f2)) / ((f3 - f0) * (f3 - f1) * (f3 - f2))
            y = (y0 * L0x) + (y1 * L1x) + (y2 * L2x) + (y3 * L3x)

            if y >= seek_level:
                seek_level = y
                seek_freq = fx

        self.highest['seek_level'] = seek_level
        self.highest['seed_freq'] = seek_freq
        print(seek_level)
        print(seek_freq)

        # interpolation end
