from equipments.equipment_base import *
from pyvisa import constants
import time


@kernel.service_decorator('esmb_fft_frequency_corr_eq')
class EquipmentFftFrequencyCorr(Equipment):
    count = 0
    values = []
    trac = []
    sums = []
    k_fact = 0
    esmb_fft_mixer = 0
    start_freq = 0
    stop_freq = 0
    freq_step = 0
    obw = 0
    no_val = 0
    freqs = []
    obw_data = dict()
    highest = dict()
    freq_error = dict()
    esmb_measure = None

    def config(self, parameters):
        print('fft conf start')
        self.count = 0
        self.check_parameters([
            'gpib_addr_f',
            'frequency_f',
            'avg_time_f',
            'avg_mode_f',
            'window_f',
            'no_val_f',
            'start_f',
            'stop_f',
            'span_f',
            'k_factor',
            'obw',
            'esmb_fft_mixer'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_time = float(parameters['avg_time_f'])
        avg_mode = str(parameters['avg_mode_f'])
        window = str(parameters['window_f'])
        self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.esmb_fft_mixer = float(parameters['esmb_fft_mixer'])
        self.center_freq = float(parameters['frequency_f'])
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq

        self.span = float(parameters['span_f'])
        self.obw = float(parameters['obw'])

        self.init_results(self.no_val)

        self.instance = self.resource_manager.open_resource('GPIB1::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        # self.instance.timeout = 5000 #tmo in ms
        self.instance.timeout = 20000000  # tmo in ms

        self.write_instance('FMT0')  # ASCII mode
        self.write_instance('HED1')  # header mode
        print(self.instance.query('REQDTN'))

        self.write_instance('UNITVAL 10\nSTOP/C\nMSPECTRM\nLINFRES\nDUALT\nCHANNEL 0\n' + window)

        # begin of actual start and stop frequency setting request
        self.start_req = (self.query_instance('LWBAND?'))  # request the start frequency
        self.start_stat = self.start_req.split(' ')
        self.start_stat = self.start_stat[1]
        print(float(self.start_stat))

        self.stop_req = (self.query_instance('UPBAND?'))  # request the stop frequency

        self.stop_stat = self.stop_req.split(' ')
        self.stop_stat = self.stop_stat[1]
        print(float(self.stop_stat))

        if (float(self.stop_freq) < float(self.start_stat)):

            self.write_instance('STRFHZ ' + str(self.start_freq))

            self.write_instance('STPFHZ ' + str(self.stop_freq))

        else:

            self.write_instance('STPFHZ ' + str(self.stop_freq))

            self.write_instance('STRFHZ ' + str(self.start_freq))

            # end of frequency req and set

        # self.write_instance('STRFHZ ' + str((self.start_freq)))
        # self.write_instance('STPFHZ ' + str((self.stop_freq)))

        # SRQ settings is required to get the status information from the instrument
        self.write_instance('MSK 251\nCES\nCSB\nSRQ 1')

        # print(self.read_instance(),"throwin away data")

        # self.write_instance('START')  # it will start the averaging method
        print('fft conf end')

    def init_results(self, no_val):
        self.no_val = no_val
        self.freq_step = self.span / no_val
        self.values = [None] * no_val
        self.freqs = [None] * no_val
        self.sums = [0] * no_val

    def measure(self, parameters, esmb_measure):

        print('meas the esmb fft freq corr')

        self.esmb_measure = esmb_measure
        self.check_parameters([
            'gpib_addr_f',
            'frequency_f',
            'avg_time_f',
            'avg_mode_f',
            'window_f',
            'no_val_f',
            'start_f',
            'stop_f',
            'span_f',
            'k_factor'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB1::' + gpib_addr + '::INSTR',
                                                                write_termination='\n',
                                                                read_termination='\n')

        start = datetime.datetime.now().timestamp()
        first_run = True
        while datetime.datetime.now().timestamp() - start < int(parameters['avg_time_f']):

            print('fft start')

            if first_run:
                self.no_val = int(self.query_instance('REQDTN').split(' ')[1])
                self.init_results(self.no_val)
                fft_delay = self.no_val / self.span
                print('fft_delay', fft_delay)
                time.sleep(fft_delay + 5)

            first_run = False

            print('data number' + str(self.query_instance('REQDTN')))

            _start = datetime.datetime.now()
            trac = self.query_instance('REQDT')
            print('fft trac' + str(trac))
            trac = trac.split(' ')
            # print('trac', trac)
            print('eredmeny' + str(trac))

            spectrum = trac[1].strip('\r\n')
            # print('s1', spectrum)
            spectrum = spectrum.split(",")

            if len(spectrum) != self.no_val:
                self.init_results(len(spectrum))

            # print('s2', spectrum)
            # print('len spectrum', len(spectrum))

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum)
            else:
                self.average_maxhold(spectrum)

            # obw számítás, polinomiálás
            self.calculate_obw()
            self.calculate_highest_level()

            interpolated_freq = self.calculate_highest_level()

            self.freq_error = self.calc_frequency_error(spectrum, interpolated_freq)

            yield dict(
                time=time.time(),
                freq_error=self.freq_error,
                result=self.values,
                freqs=self.freqs,
                obw_data=self.obw_data,
                highest=self.highest)

    def calc_frequency_error(self, spectrum, interpolated):
        self.max_value = -200
        ref_freq = 0
        ref_i = 400
        error_i = 0
        error_freq = 0

        freq_step = ((float(self.stop_freq) - float(self.start_freq)) / float(len(spectrum)))

        print('ez a center' + str(401 * freq_step) + 'ez a stop' + str(self.stop_freq) + 'ez a start' + str(
            self.start_freq))
        print('ez az interpolated' + str(interpolated))
        self.error_freq = self.center_freq - (interpolated)
        # self.error_freq = self.start_freq+(401*freq_step) - (interpolated)

        print('error:' + str(self.error_freq) + 'step:' + str(freq_step))

        self.freq_error['freq_error'] = (self.error_freq)

        return self.freq_error

    def average_linear(self, spectrum):
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None:
                self.sums[i] += v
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
        self.trac = [None] * self.no_val
        act_freq = self.start_freq
        # print(self.no_val)
        # print(len(self.values))
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact + self.esmb_measure.amp_k_fact + self.esmb_fft_mixer
            act_freq = act_freq + self.freq_step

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
            left_value_mw = 10 ** (
                    left_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            left_pow += left_value_mw
            left_freq = self.start_freq + (i * self.freq_step)
            i += 1

        self.obw_data['left_freq'] = left_freq

        # right frequency calculation
        right_pow = 0.0
        right_freq = 0
        i = self.no_val - 1
        while right_pow < border_value_mw:
            right_value_dbm = obw[i]
            right_value_mw = 10 ** (
                    right_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            right_pow += right_value_mw
            right_freq = self.stop_freq - ((self.no_val - 1 - i) * self.freq_step)
            i -= 1

        self.obw_data['right_freq'] = right_freq
        self.obw_data['band'] = right_freq - left_freq

    def calculate_highest_level(self):
        # polinominal interpolation
        # calculate in dBuV
        # calculate the highest level
        trac_interpolation = self.trac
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

        # calculate the second highest level
        if trac_interpolation[i_max - 1] >= trac_interpolation[i_max + 1]:
            i_max_second = i_max - 1
        else:
            i_max_second = i_max + 1

        second_max_freq = start_freq_max + (i_max_second * freq_step_max)

        if i_max_second > i_max:
            # polinominal interpolation
            x0 = (i_max - 1)
            x1 = i_max
            x2 = i_max_second
            x3 = (i_max_second + 1)
            x4 = (i_max_second + 2)

            # level values
            y0 = float(trac_interpolation[i_max - 1])
            y1 = float(trac_interpolation[i_max])
            y2 = float(trac_interpolation[i_max_second])
            y3 = float(trac_interpolation[i_max_second + 1])
            y4 = float(trac_interpolation[i_max + 1])
            seek_start_freq = first_max_freq
        else:
            x0 = (i_max_second - 1)
            x1 = i_max_second
            x2 = i_max
            x3 = (i_max + 1)
            x4 = (i_max + 2)

            # level values
            y0 = float(trac_interpolation[i_max_second - 1])
            y1 = float(trac_interpolation[i_max_second])
            y2 = float(trac_interpolation[i_max])
            y3 = float(trac_interpolation[i_max + 1])
            y4 = float(trac_interpolation[i_max + 2])
            seek_start_freq = second_max_freq

        f0 = float(((self.span / self.no_val) * x0) + self.start_freq)
        f1 = float(((self.span / self.no_val) * x1) + self.start_freq)
        f2 = float(((self.span / self.no_val) * x2) + self.start_freq)
        f3 = float(((self.span / self.no_val) * x3) + self.start_freq)
        f4 = float(((self.span / self.no_val) * x4) + self.start_freq)

        seek_resolution = 100
        seek_level = 0
        seek_freq = 0

        # print(x0, x1, x2, x3, x4, y0, y1, y2, y3, y4, f0, f1, f2, f3, f4)

        for i in range(0, seek_resolution - 1):
            fx = seek_start_freq + (i * (freq_step_max / seek_resolution))

            # we need to use the Lagrange polynomal to calculate the coefficients of the polinomal equation p(x) = a_n x^n + a_{n-1} x^{n-1} + ... + a_2 x^2 + a_1 x + a_0
            # we use 3rd order polinom p(x) = a_3 x^3 + a_2 x^2 + a_1 x + a_0
            # Lagrange coefficients valid for a frequency point
            # between the two highest point we need to solve the equation more than one point

            L0x = ((fx - f1) * (fx - f2) * (fx - f3) * (fx - f4)) / ((f0 - f1) * (f0 - f2) * (f0 - f3) * (f0 - f4))
            L1x = ((fx - f0) * (fx - f2) * (fx - f3) * (fx - f4)) / ((f1 - f0) * (f1 - f2) * (f1 - f3) * (f1 - f4))
            L2x = ((fx - f0) * (fx - f1) * (fx - f3) * (fx - f4)) / ((f2 - f0) * (f2 - f1) * (f2 - f3) * (f2 - f4))
            L3x = ((fx - f0) * (fx - f1) * (fx - f2) * (fx - f4)) / ((f3 - f0) * (f3 - f1) * (f3 - f2) * (f3 - f4))
            L4x = ((fx - f0) * (fx - f1) * (fx - f2) * (fx - f3)) / ((f4 - f0) * (f4 - f1) * (f4 - f2) * (f4 - f3))
            y = (y0 * L0x) + (y1 * L1x) + (y2 * L2x) + (y3 * L3x) + (y4 * L4x)

            if y >= seek_level:
                seek_level = y
                seek_freq = fx

        self.highest['seek_level'] = seek_level
        self.highest['seek_freq'] = seek_freq
        # print(seek_level)

        return float(seek_freq)
        # interpolation end
