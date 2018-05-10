import datetime
import time

from equipments.equipment_base import *

current_kernel = app.kernel()


@kernel.service_decorator('esmb_fft_frequency_corr_eq',slug='esmb_fft_frequency_corr')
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
        self.count = 0
        self.check_parameters([
            'gpib_addr_f',
            'frequency_f',
            'avg_no_f',
            'avg_mode_f',
            'window_f',
            'no_val_f',
            'start_f',
            'stop_f',
            'span_f',
            'k_factor',
            'obw'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        self.avg_no = int(parameters['avg_no_f'])
        avg_mode = str(parameters['avg_mode_f'])
        window = str(parameters['window_f'])
        self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.center_freq = float(parameters['frequency_f'])
        print('center:' + str(self.center_freq))
        # self.center_freq=12000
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

        print('config freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
        # self.instance.timeout = 5000 #tmo in ms
        self.instance.timeout = 2000  # tmo in ms szerintem 2sec boven eleg...

        # self.write_instance('SRQ1')
        # time.sleep(0.5)

        self.write_instance('CHANNEL1')
        time.sleep(2.5)
        self.write_instance('SENSA0')
        time.sleep(2.5)
        self.write_instance('SENSADV-30')
        time.sleep(2.5)
        # self.write_instance('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
        # time.sleep(0.5)
        # self.write_instance('STOP/C')  #ezt itt nem tudom micsoda, nem talaltam ilyen parancsot a gepkonyvben
        self.write_instance('STOP')
        time.sleep(2.5)
        self.write_instance('MSPECTRM')
        time.sleep(2.5)
        self.write_instance('POWERSCP')
        time.sleep(2.5)
        self.write_instance('LINFRES')
        time.sleep(2.5)
        self.write_instance('SINGLET')  # single display mode
        time.sleep(2.5)
        self.write_instance('SEL1')  # slect display 1 bar single display mode ban ez nem igazan...
        time.sleep(2.5)
        self.write_instance('CHASPCTI')
        time.sleep(2.5)

        self.write_instance(str(window))
        # self.write_instance('LAGWHANN')
        # self.write_instance('LAGWRECT')
        time.sleep(5.5)

        '''
        if parameters['avg_mode_f'] == 'SUM':
            self.write_instance('AVGSUM')
            time.sleep(0.5)
            self.write_instance('AVGNO' + str(avg_no))
            time.sleep(0.5)
        else:
            self.write_instance('AVGEXP')
            time.sleep(0.5)
            self.write_instance('AVGNO' + str(avg_no))
            time.sleep(0.5)
            self.write_instance('AVGLIMIT' + str(avg_no))
            time.sleep(0.5)

        self.write_instance('AVGOVLMX')
        time.sleep(0.5)
        '''

        '''
        # begin of actual start and stop frequency setting request
        self.start_req = (self.query_instance('LWBAND?'))  # request the start frequency
        time.sleep(0.5)
        self.start_stat = self.start_req.split(' ')
        self.start_stat = self.start_stat[1]
        print('start' + str(float(self.start_stat)))

        self.stop_req = (self.query_instance('UPBAND?'))  # request the stop frequency
        time.sleep(0.5)
        self.stop_stat = self.stop_req.split(' ')
        self.stop_stat = self.stop_stat[1]
        print('stop' + str(float(self.stop_stat)))
        if (float(self.stop_freq) < float(self.start_stat)):
            self.write_instance('STRFHZ ' + str(self.start_freq))
            time.sleep(0.5)
            self.write_instance('STPFHZ ' + str(self.stop_freq))
            time.sleep(0.5)
        else:
            self.write_instance('STPFHZ ' + str(self.stop_freq))
            time.sleep(0.5)
            self.write_instance('STRFHZ ' + str(self.start_freq))
            time.sleep(0.5)
        '''

        # self.write_instance('FRANGKHZ80')  #set up the upper frequency range to 80KHz
        # time.sleep(2.5)
        self.write_instance('STRFHZ' + str(self.start_freq))
        time.sleep(5.5)
        self.write_instance('STPFHZ' + str(self.stop_freq))
        time.sleep(5.5)

        # self.write_instance('YSCAUTO')
        # time.sleep(2.5)

        # end of frequency req and set

        # self.write_instance('START')
        # self.write_instance('STRFHZ ' + str(self.start_freq))
        # self.write_instance('STPFHZ ' + str(self.stop_freq))

        # SRQ settings is required to get the status information from the instrument

        # self.write_instance('START') #ezt nem egesezen ertem miert kell itt az atlagolas elinditani...
        # time.sleep(0.5)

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
            'avg_no_f',
            'avg_mode_f',
            'window_f',
            'no_val_f',
            'start_f',
            'stop_f',
            'span_f',
            'k_factor'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_no = str(parameters['avg_no_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB1::' + gpib_addr + '::INSTR',
                                                                write_termination='\n',
                                                                read_termination='\n')

        if parameters['avg_mode_f'] == 'SUM':
            self.write_instance('AVGSUM')
            time.sleep(2.5)
            self.write_instance('AVGNO' + avg_no)
            time.sleep(2.5)
        else:
            self.write_instance('AVGEXP')
            time.sleep(2.5)
            self.write_instance('AVGNO' + avg_no)
            time.sleep(2.5)
            self.write_instance('AVGLIMIT' + avg_no)
            time.sleep(2.5)

        self.write_instance('AVGREJEC0')
        time.sleep(2.5)
        self.write_instance('AVGOVLMX')
        time.sleep(2.5)


        self.write_instance('START')  # itt inditjuk az atlagolast
        time.sleep(2.5)

        start = datetime.datetime.now().timestamp()
        fft_delay = self.no_val / self.span
        # fft_delay = fft_delay+int(avg_no)
        # fft_delay = fft_delay+5 #kell meg 5sec az adat atvitelre
        # self.no_val = int(self.query_instance('REQDTN').split(' ')[1])
        self.no_val = 801  # TODO ez itt megint egy jol beegetett parameter :(
        self.init_results(self.no_val)
        print('fft_delay', fft_delay)
        """  801 pont - 1 a kerek értékekért """
        delay = (self.no_val - 1) / self.span
        delay += self.avg_no
        self.delay_blocking(delay)

        self.write_instance('CHAPWSPA')
        # time.sleep(int(avg_no))  # TODO it is the same with the mo of avaraged samples
        #  - Ez a delay mar benne van felette levo func callba
        #self.write_instance('CHASPCTI')
        time.sleep(5.5)

        #self.write_instance('YSCAUTO')
        #time.sleep(2.5)

        _start = datetime.datetime.now()
        #buff  = self.query_instance('REQDTN')
        #print('buff.:', buff)
        #time.sleep(5.5)
        trace = self.query_instance('REQDT')
        #trace = self.query_instance('REQDT')
        print('trace.........:' + str(trace))

        trac = trace.split(' ')[1].strip('\r\n').strip('\r').strip('\n')
        print('trac..........: ', trac)

        spectrum_array = self.parse_trace(trac)
        # spectrum = trac
        # print('s1', spectrum)
        # spectrum_array = spectrum.split(",")
        print('spectrum_array: ', spectrum_array)

        if len(spectrum_array) != self.no_val:
            self.init_results(len(spectrum_array))

        self.count += 1
        if parameters['avg_mode_f'] == 'LINEAR':
            self.average_linear(spectrum_array)
        else:
            self.average_maxhold(spectrum_array)

        # obw számítás, polinomiálás
        self.calculate_obw()
        self.calculate_highest_level()


        interpolated_freq = self.calculate_highest_level()

        self.freq_error = self.calc_frequency_error(spectrum_array, interpolated_freq)

        yield dict(
                time=time.time(),
                freq_error=self.freq_error,
                result=self.values,
                freqs=self.freqs,
                obw_data=self.obw_data,
                highest=self.highest)

    def parse_trace(self, trac):
        splitted_trac = trac.split(",")
        spectrum_array = []
        for raw_item in splitted_trac:
            try:
                item = float(raw_item)
                spectrum_array.append(item)
            except ValueError as e:
                self.logger.warning('float konvertalasi hiba: %s' % str(e))
        return spectrum_array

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
        self.error_freq=float(self.center_freq)-float(interpolated)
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
        # instead polinominal interpolation the result will be iterated
        # calculate in dBuV
        # calculate the highest level
        trac_interpolation = self.trac
        first_max_level = 0.0 #init the min level
        second_max_level=0.0
        first_max_freq = 0
        second_max_freq=0
        start_freq_max = self.start_freq
        freq_step_max = self.freq_step
        i_max = 0
        i_max_second=0

        for i, v in enumerate(trac_interpolation):
            if v >= first_max_level:
                first_max_level = v
                first_max_freq = start_freq_max + (i * freq_step_max)
                i_max = i

        #we need determine on which is the upper/downer frequency
        print('fft new max level and freq:'+str(first_max_level)+','+str(first_max_freq))


        for i, v in enumerate(trac_interpolation):
            if (v >= second_max_level and i!=i_max):
                second_max_level = v
                second_max_freq = start_freq_max + (i * freq_step_max)
                i_max_second = i

        print('fft new max level and freq:' + str(second_max_level) + ',' + str(second_max_freq))

        #initialize the lookup tables
        delta_level_corr_lookup="1.42,1.33,1.23,1.14,1.05,0.97,0.89,0.81,0.74,0.67,0.61,0.55,0.49,0.43,0.38,0.33,0.29,0.25,0.21,0.18,0.14,0.12,0.09,0.07,0.05,0.04,0.02,0.01,0.01,0.00,0.00" #these corrections are in dB
        delta_freq_corr_lookup="0.50,0.48,0.47,0.45,0.43,0.41,0.40,0.38,0.36,0.35,0.33,0.31,0.29,0.28,0.26,0.24,0.23,0.21,0.19,0.18,0.16,0.14,0.13,0.11,0.10,0.08,0.06,0.05,0.03,0.02,0.00" #these corrections are in propagation so we need multiply by the freq_step


        #crate the delta freq lookup table
        delta_level_lookup_part=0
        delta_level_lookup=""
        min_diff=6

        amp_diff=first_max_level-second_max_level

        index = 0
        interpolation_index=0
        while delta_level_lookup_part <= 6:
            if index == 0:
                delta_level_lookup = str(delta_level_lookup_part)
            else:
                delta_level_lookup = str(delta_level_lookup) + ',' + str(delta_level_lookup_part)
            amp_interpol_diff=amp_diff-delta_level_lookup_part
            if (abs(amp_interpol_diff)<=min_diff):
                min_diff=abs(amp_interpol_diff)
                interpolation_index=index

            delta_level_lookup_part = round(delta_level_lookup_part + 0.2, 2)
            index = index + 1  # determine the resolution of the lookup tables


        level_correction=float((delta_level_corr_lookup.split(","))[interpolation_index])
        frequency_correction=float(freq_step_max)*(float(((delta_freq_corr_lookup.split(","))[interpolation_index])))

        if first_max_freq<=second_max_freq:
            seek_freq=self.highest['seek_freq'] = first_max_freq + frequency_correction
        else:
            seek_freq=self.highest['seek_freq'] = first_max_freq - frequency_correction

        seek_level=self.highest['seek_level'] = first_max_level+level_correction

        # print('esmb seek level'+str(seek_level))
        # print(seek_freq)
        return float(seek_freq)
        # interpolation end
