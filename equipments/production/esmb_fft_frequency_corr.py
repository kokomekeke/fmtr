import datetime
import time
from equipments.production import field_strength_esmb
from app.models import GlobalVar
from equipments.equipment_base import *
import visa

import numpy as np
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
        #self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.center_freq = float(parameters['frequency_f'])
        print('center:' + str(self.center_freq))
        # self.center_freq=12000
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])

        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq
        esmb_frequency = float(parameters['receiver_frequency_f'])

        esmb_meas_time = float(parameters['meas_time_f'])
        esmb_bw = float(parameters['bw_f'])
        esmb_dem = str(parameters['dem_f'])
        esmb_det = str(parameters['det_f'])
        esmb_ip_addr = str(parameters['ip_addr_f'])
        esmb_port = str(parameters['port_f'])

        self.span = float(parameters['span_f'])
        self.obw = float(parameters['obw'])

        esmb_module = field_strength_esmb.EquipmentFieldStrengthESMB()
        esmb_module.config(parameters)
        #self.init_results(self.no_val)

        #self.init_results(self.no_val)
        self.mixer_fact = GlobalVar.get(key='esmb_fft_mixer').value

        self.instance = self.resource_manager.open_resource('GPIB1::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        self.esmb_instance = self.resource_manager.open_resource(
            'TCPIP0::' + esmb_ip_addr + '::' + esmb_port + '::SOCKET',
            write_termination='\n', read_termination='\n')

        self.esmb_instance.write('FREQ ' + str(esmb_frequency) + ' HZ')
        self.esmb_instance.write('BAND ' + str(esmb_bw) + ' Hz')
        self.esmb_instance.write('INP:ATT:MODE LOWD')
        self.esmb_instance.write('INP:ATT:AUTO OFF')
        self.esmb_instance.write('MEAS:TIME ' + str(esmb_meas_time) + ' ms')
        self.esmb_instance.write('DET ' + esmb_det)
        self.esmb_instance.write('DEM ' + esmb_dem)
        self.esmb_instance.write('*TRG')
        self.esmb_lev = self.esmb_instance.query('SENS:DATA?')


        # self.instance.timeout = 5000 #tmo in ms
        self.instance.timeout = 2000  # tmo in ms szerintem 2sec boven eleg...

        # self.instance.write('SRQ1')
        # time.sleep(0.5)

        self.delay_non_blocking(57.0, 'CONFIG')

        # delay 1.5sec

        print('REQER----------------')
        #self.instance.write('++addr 8')
        #self.instance.write('++auto 0')
        #buff = self.instance.write('REQER')
        #print('write1.: ', buff)
        time.sleep(1.5)
        self.instance.write('DEL2')  # set EOI
        time.sleep(4)


        # delay 5.5 sec
        self.instance.write('CHANNEL1')
        time.sleep(0.5)
        self.instance.write('SENSA0')  # manual sens
        # self.instance.write('SENSA1')  #auto sensitivity
        time.sleep(0.5)
        #self.instance.write('SENSADV-35') #in the case of fixed
        if float(self.esmb_lev) >= 60:
            self.instance.write('SENSADV-20')  # manual sens level
        elif float(self.esmb_lev) >= 40:
            self.instance.write('SENSADV-40')  # manual sens level
        else:
            self.instance.write('SENSADV-60')  # manual sens level
        # self.instance.write('AUTORNGA1')   #auto range up and down
        time.sleep(4)
        # self.instance.write('AUTORNGA1')   #auto range up and down
        # self.instance.write('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
        # time.sleep(0.5)
        # self.instance.write('STOP/C')  #ezt itt nem tudom micsoda, nem talaltam ilyen parancsot a gepkonyvben
        self.instance.write('STOP')
        time.sleep(0.5)
        self.instance.write('MSPECTRM')
        time.sleep(0.5)
        self.instance.write('POWERSCP')
        time.sleep(0.5)
        self.instance.write('LINFRES')
        time.sleep(0.5)
        self.instance.write('SINGLET')  # single display mode
        time.sleep(0.5)
        self.instance.write('SEL1')  # slect display 1 bar single display mode ban ez nem igazan...
        time.sleep(0.5)
        self.instance.write('CHASPCTI')
        time.sleep(0.5)

        self.instance.write(str(window))
        # self.instance.write('LAGWHANN')
        # self.instance.write('LAGWRECT')
        time.sleep(0.5)

        # self.instance.write('FRANGKHZ80')  #set up the upper frequency range to 80KHz
        # time.sleep(2.5)
        # 5.0 sec
        #here set everything to 0
        self.instance.write('STRFHZ0')
        time.sleep(5)
        self.instance.write('STPFHZ80000')
        time.sleep(5)

        print('act start and stop freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
        # 5.0 sec
        self.start_freq_m = int(1000 * self.start_freq)
        self.write_instance('STRFMHZ' + str(int(self.start_freq_m)))
        time.sleep(5)
        self.stop_freq_m = int(1000 * self.stop_freq)
        self.write_instance('STPFMHZ' + str(int(self.stop_freq_m)))
        time.sleep(5)

        # self.instance.write('YSCAUTO')
        # time.sleep(2.5)

        # end of frequency req and set

        # self.instance.write('START')
        # self.instance.write('STRFHZ ' + str(self.start_freq))
        # self.instance.write('STPFHZ ' + str(self.stop_freq))

        # SRQ settings is required to get the status information from the instrument

        # self.instance.write('START') #ezt nem egesezen ertem miert kell itt az atlagolas elinditani...
        # time.sleep(0.5)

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

        esmb_ip_addr = str(parameters['ip_addr_f'])
        esmb_port = str(parameters['port_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB1::' + gpib_addr + '::INSTR',
                                                                write_termination='\n',
                                                                read_termination='\n')

            self.esmb_instance = self.resource_manager.open_resource(
                'TCPIP0::' + esmb_ip_addr + '::' + esmb_port + '::SOCKET',
                write_termination='\n', read_termination='\n')

        att_stat = int(self.esmb_instance.query('INPut:ATTenuation:STATe?'))
        if att_stat == 1:
            self.amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
        else:
            self.amp_k_fact = 0
        self.delay_non_blocking(15 + 10, "MEASURE PREPARE")
        # 15 sec delay
        if parameters['avg_mode_f'] == 'SUM':
            self.write_instance('AVGSUM')
            time.sleep(2.5)
            self.write_instance('AVGNO' + avg_no)
            time.sleep(2.5)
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
        try:
            self.no_val = int(self.query_instance('REQDTN').split(' ')[1])-1
        except Exception as ex:
            self.no_val=800
            self.logger.error('ESMB-FFT corr occured error in data num req;' + str(ex))

        fft_delay = self.no_val / self.span
        # fft_delay = fft_delay+int(avg_no)
        # fft_delay = fft_delay+5 #kell meg 5sec az adat atvitelre

        #self.no_val = 801  # TODO ez itt megint egy jol beegetett parameter :(

        print('fft_delay', fft_delay)
        """  801 pont - 1 a kerek értékekért """
        self.delay_blocking((self.no_val - 1) / self.span, "MEASURE")
        self.delay_blocking(self.avg_no, "AVERAGE")
        self.delay_non_blocking(15.0, "READOUT")
        
        # 5sec avg disply bekapcsolas
        self.write_instance('CHAPWSPA')
        time.sleep(5.0)

        #self.write_instance('YSCAUTO')
        #time.sleep(2.5)

        _start = datetime.datetime.now()
        # 3sec adat kiolvasas


        try:
            trace = self.query_instance('REQDT')
        except visa.VisaIOError:
            self.logger.warning('occured a tmo in fft req data')

            return 0

        # TODO exception handling to prevent not expected data

        print('trace.........:' + str(trace))

        trac = trace.split(' ')[1]
        print('trac..........: ', trac)
        # TODO excite spectrum contain any not excaptable data replace it, if the length is not enough index err and extend it
        trac_elem = trac.split(',')
        print('trac len:' + str(len(trac_elem)))
        print('trac elements:' + str(trac_elem))
        self.no_val = len(trac_elem)
        trac = ""
        for i_err_handle in range(0, len(trac_elem)):  # TODO get the no of values from sw
            # print('zero samp:'+str(trac_elem[0]))
            # print('end samp:' + str(trac_elem[799]))
            try:
                act_elem = float(trac_elem[i_err_handle])
                if i_err_handle == 0:
                    trac = str(act_elem)
                else:
                    trac = trac + ',' + str(act_elem)
            except (ValueError):
                # print('occured a value or index error')
                self.logger.warning('occured a value error with element:' + str(trac_elem[i_err_handle]))
                act_elem = float('-100.02E+00')
                if i_err_handle == 1:
                    trac = str(act_elem)
                else:
                    trac = trac + ',' + str(act_elem)

        spectrum_array = self.parse_trace(trac)
        if float(min(spectrum_array)) < -800:
            print('goto config')
            # TODO goto config, begin process again
            self.config(parameters=parameters)
        else:
            # print('s1', spectrum)
            print('spectrum_array: ', spectrum_array)

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum_array)
            else:
                self.average_maxhold(spectrum_array)

            # obw számítás, polinomiálás
            self.calculate_obw()
            self.calculate_highest_level()


            interpolated_freq = self.calculate_highest_level_parabolic()

            self.freq_error = self.calc_frequency_error(spectrum_array, interpolated_freq)

            yield dict(
                    time=time.time(),
                    freq_error=self.freq_error,
                    result=self.values,
                    freqs=self.freqs,
                    obw_data=self.obw_data,
                    highest=self.highest,
                    amp_k_fact=self.amp_k_fact,
                    seek_freq=0)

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
        self.values = [None] * len(spectrum)
        self.sums = [None] * len(spectrum)
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None:
                self.sums[i] += v
                self.values[i] = v
            else:
                self.sums[i] += v
                self.values[i] = self.sums[i] / self.count

    def average_maxhold(self, spectrum):
        self.values = [None] * len(spectrum)
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None or v > float(self.values[i]):
                self.values[i] = v

    def calculate_obw(self):
        obw = [None] * len(self.values)
        self.trac = [None] * len(self.values)
        self.freqs = [None] * len(self.values)
        act_freq = self.start_freq
        # print(self.no_val)
        # print(len(self.values))
        print('data req obw:' + str(self.values))
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact + self.amp_k_fact + self.mixer_fact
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
        self.logger.warning('ESMB-FFT trac len:' + str(len(self.trac)))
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
        #print('fft new max level and freq:'+str(first_max_level)+','+str(first_max_freq))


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

            delta_level_lookup_part = round(delta_level_lookup_part + 0.1, 2)
            index = index + 1  # determine the resolution of the lookup tables


        level_correction=float((delta_level_corr_lookup.split(","))[interpolation_index])
        frequency_correction=float(freq_step_max)*(float(((delta_freq_corr_lookup.split(","))[interpolation_index])))

        if first_max_freq<=second_max_freq:
            seek_freq=self.highest['seek_freq'] = first_max_freq + frequency_correction
        else:
            seek_freq=self.highest['seek_freq'] = first_max_freq - frequency_correction

        seek_level=self.highest['seek_level'] = first_max_level+level_correction

        self.logger.warning('ESMB-FFT measured MAX value:'+str(first_max_level))
        self.logger.warning('ESMB-FFT measured MAX freq:' + str(first_max_freq))
        self.logger.warning('ESMB-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('ESMB-FFT calculated MAX freq:' + str(seek_freq))

        return float(seek_freq)
        # interpolation end

    def calculate_highest_level_parabolic(self):
        # TODO this interpolation method is corresponding to 200 page of SMH
        freq_step = (self.stop_freq - self.start_freq) / (len(self.trac) - 1)
        trac_interpolation = self.trac  # only use the trac
        print('CURR trac:' + str(trac_interpolation))
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        (max_level, max_index) = max((v, i) for i, v in enumerate(trac_interpolation))
        left_left_level = trac_interpolation[max_index - 2]
        left_level = trac_interpolation[max_index - 1]
        right_level = trac_interpolation[max_index + 1]
        right_right_level = trac_interpolation[max_index + 2]

        max_freq = ((max_index * freq_step) + self.start_freq)
        left_left_freq = (((max_index - 2) * freq_step) + self.start_freq)
        left_freq = (((max_index - 1) * freq_step) + self.start_freq)
        right_freq = (((max_index + 1) * freq_step) + self.start_freq)
        right_right_freq = (((max_index + 2) * freq_step) + self.start_freq)

        print('left left=' + str(left_left_freq))
        print('right=' + str(right_freq))
        print('right right=' + str(right_right_freq))
        self.logger.debug('searched max level:' + str(max_level) + 'searched max index:' + str(max_index))
        # TODO carrying out the interpolation
        numerator_sum = 0
        denominator_sum = 0

        for i in range(max_index - 3, max_index + 3, 1):
            print('curr freq in interp:' + str((i * freq_step) + self.start_freq))
            numerator_sum += float(trac_interpolation[i]) * ((i * freq_step) + self.start_freq)
            denominator_sum += float(trac_interpolation[i])

        seek_freq = numerator_sum / denominator_sum

        self.logger.warning('ESMB-FFT measured MAX value:' + str(max_level))
        self.logger.warning('ESMB-FFT measured MAX index+freq:' + str(max_index) + ',:' + str(freq_step))
        # self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('ESMB-FFT calculated MAX freq:' + str(seek_freq))
        # seek freq is a frequency value what we calculate with the interpolation
        # TODO calculate the exact level in the knowledge of the exact frequency

        print('FREQ to LU, left:' + str(left_freq) + ',max:' + str(max_freq) + ',right:' + str(right_freq))

        parab_0_freq = float(left_left_freq)
        parab_1_freq = float(left_freq)
        parab_2_freq = float(max_freq)
        parab_3_freq = float(right_freq)
        parab_4_freq = float(right_right_freq)

        parab_0_level = left_left_level
        parab_1_level = left_level
        parab_2_level = max_level
        parab_3_level = right_level
        parab_4_level = right_right_level

        # TODO quadratic from 5 points
        y1 = parab_0_level
        y2 = parab_1_level
        y3 = parab_2_level
        y4 = parab_3_level
        y5 = parab_4_level

        x1 = parab_0_freq
        x2 = parab_1_freq
        x3 = parab_2_freq
        x4 = parab_3_freq
        x5 = parab_4_freq
        h = x5 - x4

        C0 = y1
        C1 = -((25 * y1) - 48 * y2 + 36 * y3 - 16 * y4 + 3 * y5) / (12 * h)
        C2 = (35 * y1 - 104 * y2 + 114 * y3 - 56 * y4 + 11 * y5) / (24 * h * h)
        C3 = -(5 * y1 - 18 * y2 + 24 * y3 - 14 * y4 + 3 * y5) / (12 * h * h * h)
        C4 = (y1 - 4 * y2 + 6 * y3 - 4 * y4 + y5) / (24 * h * h * h * h)

        print('CURR coeff:C0' + str(C0) + ';C1:' + str(C1) + ';C2:' + str(C2) + ';C3:' + str(C3) + ';C4:' + str(C4))

        # x=seek_freq
        # seek_level_3 = C0 + C1 * (x - x1) + (C2 * (x - x1) ** 2) + (C3 * (x - x1) ** 3) + (C4 * (x - x1) ** 4)

        print('CURR freq range:start:' + str(x1) + ';end:' + str(x5))
        end = 100
        iter_step = (x5 - x1) / ((end) - 1)

        for i in range(0, end, 1):
            x = (left_left_freq + (i * iter_step))
            #print('CURR freq:' + str(x))
            iter_level = C0 + C1 * (x - x1) + (C2 * (x - x1) ** 2) + (C3 * (x - x1) ** 3) + (C4 * (x - x1) ** 4)
            #print('CURR lev:' + str(iter_level))
            if i == 0:
                seek_level_3 = iter_level
            else:
                if seek_level_3 <= iter_level:
                    seek_level_3 = iter_level
                    seek_freq_3 = x

        #print('calculated lev3:' + str(seek_level_3))
        #print('calculated freq3:' + str(seek_freq_3))

        self.highest['seek_freq'] = seek_freq_3
        self.highest['seek_level'] = seek_level_3

        return float(seek_freq_3)
        # interpolation end

    def calculate_highest_level_smh(self):
        #TODO this interpolation method is corresponding to 200 page of SMH
        freq_step=(self.stop_freq-self.start_freq)/(len(self.trac)-1)
        trac_interpolation = self.trac
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        (max_level, max_index) = max((v, i) for i, v in enumerate(trac_interpolation))
        print('searched max level:'+str(max_level)+'searched max index:'+str(max_index))
        #TODO carrying out the interpolation
        numerator_sum=0
        denominator_sum=0
        for i in range(max_index-3, max_index+3, 1):
            print('curr freq in interp:'+str((i*freq_step)+self.start_freq))
            numerator_sum+=float(trac_interpolation[i])*((i*freq_step)+self.start_freq)
            denominator_sum+=float(trac_interpolation[i])

        seek_freq=numerator_sum/denominator_sum

        self.logger.warning('ESMB-FFT measured MAX value:' + str(max_level))
        self.logger.warning('ESMB-FFT measured MAX index+freq:' + str(max_index)+',:'+str(freq_step))
        #self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('ESMB-FFT calculated MAX freq:' + str(seek_freq))
        #seek freq is a frequency value what we calculate with the interpolation
        #TODO calculate the exact level in the knowledge of the exact frequency
        delta_level_corr_lookup = [1.42,1.33,1.23,1.14,1.05,0.97,0.89,0.81,0.74,0.67,0.61,0.55,0.49,0.43,0.38,0.33,0.29,0.25,0.21,0.18,0.14,0.12,0.09,0.07,0.05,0.04,0.02,0.01,0.01,0.00,0.00]  # these corrections are in dB
        delta_freq_corr_lookup = [0.50,0.48,0.47,0.45,0.43,0.41,0.40,0.38,0.36,0.35,0.33,0.31,0.29,0.28,0.26,0.24,0.23,0.21,0.19,0.18,0.16,0.14,0.13,0.11,0.10,0.08,0.06,0.05,0.03,0.02,0.00]  # these corrections are in relative so we need multiply by the freq_step
        if float(seek_freq)>=float((max_index*freq_step)+self.start_freq):
            #TODO on the right side
            freq_diff_right=float(seek_freq)-float((max_index*freq_step)+self.start_freq)
            self.logger.warning('ESMB-FFT right side curr freq diff:' + str(freq_diff_right))
            freq_diff_rel = float(freq_diff_right) / float(freq_step)

        if float(seek_freq) < float((max_index * freq_step) + self.start_freq):
            #TODO on the left side
            freq_diff_left = float((max_index * freq_step) + self.start_freq)-float(seek_freq)
            self.logger.warning('ESMB-FFT right side curr freq diff:' + str(freq_diff_left))

            freq_diff_rel=float(freq_diff_left)/float(freq_step)
        #TODO if rel freq diff greater than 0.5 let consider the mirrored lookup table
        if freq_diff_rel>0.5:
            freq_diff_rel=freq_diff_rel-0.5

        self.logger.warning('ESMB-FFT rel freq diff:' + str(freq_diff_rel))
        #TODO carry out the interpolation cycle
        print('curr len of lookup:'+str(len(delta_freq_corr_lookup)))
        for i in range(0,len(delta_freq_corr_lookup), 1):
            print('current index:'+str(delta_freq_corr_lookup[i]))
            if (float(freq_diff_rel)<=float(delta_freq_corr_lookup[i])) and (float(freq_diff_rel)>float(delta_freq_corr_lookup[i+1])):
                level_corr=float(delta_level_corr_lookup[i])

        self.logger.warning('ESMB-FFT level corr:' + str(level_corr))
        seek_level=max_level+level_corr


        self.highest['seek_freq']=seek_freq
        self.highest['seek_level']=seek_level
        # interpolation end
        return float(seek_freq)
