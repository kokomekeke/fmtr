import datetime
from app.models import db_session, Antenna
from equipments.production import field_strength_ek
import time
import visa
from pyvisa import constants

from equipments.equipment_base import *
import numpy as np


@kernel.service_decorator('fft_frequency_corr_eq', slug='fft_frequency_corr')
class EquipmentFftFrequencyCorr(Equipment):
    count = 0
    values = []
    trac = []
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
    freq_error = dict()
    ek_frequency = 0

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
            'obw',
            'bw_f',
            'obw',
            'meas_time_f',
            'receiver_frequency_f',
            'dem_f'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        self.avg_no = float(parameters['avg_no_f'])
        avg_mode = str(parameters['avg_mode_f'])
        window = str(parameters['window_f'])
        self.no_val = int(parameters['no_val_f'])
        self.k_fact = float(parameters['k_factor'])
        self.center_freq = float(parameters['frequency_f'])
        print('center:' + str(self.center_freq))
        # self.center_freq=12000
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.ek_freq = float(parameters['receiver_frequency_f'])
        self.ek_meas_time = float(parameters['meas_time_f'])
        self.ek_dem = str(parameters['dem_f'])
        self.ek_bw = float(parameters['bw_f'])
        ek_port = str(parameters['port_f'])
        baud_rate = 2400
        parity_value = 'odd'
        data_bits = 7

        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq

        self.span = float(parameters['span_f'])
        self.obw = float(parameters['obw'])

        ek_module = field_strength_ek.EquipmentFieldStrengthEK()
        ek_module.config(parameters)

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                            write_termination='\n',
                                                            read_termination='\n')

        ek_visa_resource_address = self.resolve_serial_address_platform_independent(address_part=ek_port)
        self.ek_instance = self.resource_manager.open_resource(ek_visa_resource_address, read_termination='\r',
                                                            write_termination='\r\n')

        self.ek_instance.baud_rate = baud_rate
        self.ek_instance.data_bits = data_bits
        self.ek_instance.timeout = 20000

        # parity setting
        # it can be "even" "odd" "none"
        if parity_value == "odd":
            self.ek_instance.parity = constants.Parity.odd

        if parity_value == "none":
            self.ek_instance.parity = constants.Parity.none

        if parity_value == "even":
            self.ek_instance.parity = constants.Parity.even

        print('config freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
        # self.instance.timeout = 5000 #tmo in ms
        self.ek_instance.timeout = 2000  # tmo in ms szerintem 2sec boven eleg...
        # before fft measure we should set the EK 895 ###############################################################
        self.ek_instance.write('A00R0')
        # print('erre atall'+str(self.instance.query('A00R?')))

        print('ek frei:' + str(self.ek_freq))

        self.ek_instance.write('A00F' + str(int(self.ek_freq)))

        self.ek_instance.write('A00R0')
        self.ek_instance.write('A00DWC' + str(self.ek_meas_time))
        # ezt a szunetet miert irjuk ki? nem okoz ez valami ismeretlen parancs valaszt?
        self.ek_instance.write(" ")

        # set demodulation mode
        if self.ek_dem == "AM":
            self.ek_instance.write('A00I1')
        if self.ek_dem == "CW":
            self.ek_instance.write('A00I5')
        if self.ek_dem == "LSB":
            self.ek_instance.write('A00I3')
        if self.ek_dem == "USB":
            self.ek_instance.write('A00I2')

        """ Itt állítjuk be a sávszéleséget. """
        self.ek_instance.write('A00W' + str(self.ek_bw))

        # itt harmadszor irjuk ki az AGC modot, tenyleg kell ennyiszer?
        self.ek_instance.write('A00R0')  # set the receiver to AGC

        print('EK895REC: start the measurement')
        # start the measurement
        self.ek_instance.write('A00STC')
        self.ek_instance.write('ACO')

        while (1):
            try:
                self.compensation_level = (self.ek_instance.query('A00L?'))
                print(self.compensation_level)
                if self.compensation_level.strip('\n')[1] == 'P0':
                    self.compensation_level = (self.ek_instance.query('A00L?'))
                elif self.compensation_level.strip('\n')[1] == 'P1':
                    self.compensation_level = (self.ek_instance.query('A00L?'))
                else:
                    break
            except UnicodeDecodeError:
                print('error a rendszerben')
            time.sleep(1)

        try:
            measurement = int(self.compensation_level).strip('\nLP')
            # print("ek measurement send to:" + str(measurement))

        except:
            app.kernel().app.logger.warning("Occured a DATA fault in ek fs production")
            measurement = 0

        # measurement=10
        self.ek_instance.write('A00R2')  # set to DGC

        self.ek_instance.write('A00D' + str(int(measurement) - 6))

        # END of EK 895 config ######################################################################################
            # self.instance.write('SRQ1')
            # time.sleep(0.5)

        # self.instance.timeout = 5000 #tmo in ms
        self.instance.timeout = 2000  # tmo in ms szerintem 2sec boven eleg...

        # self.write_instance('SRQ1')
        # time.sleep(0.5)
        self.delay_non_blocking(55.0, "CONFIG")
        # delay 5.5 sec

        self.write_instance('CHANNEL1')
        time.sleep(0.5)
        self.write_instance('SENSA0')
        time.sleep(0.5)
        self.instance.write('SENSADV-10')
        '''
        if float(measurement) >= 60:
            self.instance.write('SENSADV-20')  # manual sens level
        elif float(measurement) >= 40:
            self.instance.write('SENSADV-40')  # manual sens level
        else:
            self.instance.write('SENSADV-60')  # manual sens level
        time.sleep(0.5)
        
        '''
        # self.write_instance('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
        # time.sleep(0.5)
        # self.write_instance('STOP/C')  #ezt itt nem tudom micsoda, nem talaltam ilyen parancsot a gepkonyvben
        self.write_instance('STOP')
        time.sleep(0.5)
        self.write_instance('MSPECTRM')
        time.sleep(0.5)
        self.write_instance('POWERSCP')
        time.sleep(0.5)
        self.write_instance('LINFRES')
        time.sleep(0.5)
        self.write_instance('SINGLET')  # single display mode
        time.sleep(0.5)
        self.write_instance('SEL1')  # slect display 1 bar single display mode ban ez nem igazan...
        time.sleep(0.5)
        self.write_instance('CHASPCTI')
        time.sleep(0.5)

        self.write_instance(str(window))
        # self.write_instance('LAGWHANN')
        # self.write_instance('LAGWRECT')
        time.sleep(0.5)

        # self.write_instance('FRANGKHZ20')  # set up the upper frequency range to 80KHz
        # time.sleep(2.5)

        self.logger.info('act start and stop freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
        # 5.0 sec
        self.instance.write('STRFHZ0')
        time.sleep(5)
        self.instance.write('STPFHZ80000')

        self.start_freq_m = int(1000 * self.start_freq)
        self.write_instance('STRFMHZ' + str(int(self.start_freq_m)))
        time.sleep(5)
        self.stop_freq_m = int(1000 * self.stop_freq)
        self.write_instance('STPFMHZ' + str(int(self.stop_freq_m)))
        time.sleep(5)

        # self.write_instance('YSCAUTO')
        # time.sleep(2.5)

        # end of frequency req and set

        # self.write_instance('START')
        # self.write_instance('STRFHZ ' + str(self.start_freq))
        # self.write_instance('STPFHZ ' + str(self.stop_freq))

        # SRQ settings is required to get the status information from the instrument

        # self.write_instance('START') #ezt nem egesezen ertem miert kell itt az atlagolas elinditani...
        # time.sleep(0.5)


    def measure(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_no_f', 'avg_mode_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f', 'k_factor', 'obw'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_no = str(parameters['avg_no_f'])
        ek_port = str(parameters['port_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB::' + gpib_addr + '::INSTR',
                                                                write_termination='\n',
                                                                read_termination='\n')

            ek_visa_resource_address = self.resolve_serial_address_platform_independent(address_part=ek_port)
            self.ek_instance = self.resource_manager.open_resource(ek_visa_resource_address, read_termination='\r',
                                                                   write_termination='\r\n')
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
        fft_delay = self.no_val / self.span
        # fft_delay = fft_delay+int(avg_no)
        # fft_delay = fft_delay+5 #kell meg 5sec az adat atvitelre
        try:
            self.no_val = int(self.query_instance('REQDTN').split(' ')[1])
        except Exception as ex:
            self.logger.error('EK-FFT corr occured error in data num req;' + str(ex))
            self.no_val=800

        print('fft_delay', fft_delay)
        self.delay_blocking((self.no_val - 1) / self.span, "MEASURE")
        self.delay_blocking(self.avg_no, "AVERAGE")
        self.delay_non_blocking(15.0, "READOUT")

        # 5sec avg disply bekapcsolas
        self.write_instance('CHAPWSPA')
        time.sleep(5.0)

        # self.write_instance('YSCAUTO')
        # time.sleep(0.5)

        _start = datetime.datetime.now()
        # 3sec adat kiolvasas
        try:
            trac = self.query_instance('REQDT')
        except visa.VisaIOError:
            self.logger.warning('occured a tmo in fft req data')
            return 0
        print('trac:' + str(trac))

        trac = trac.split(' ')[1]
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

        spectrum = self.parse_trace(trac)
        # print('s1', spectrum)
        #spectrum = spectrum_array.split(",")
        if float(spectrum[1]) < -800:
            # TODO goto config, begin process again
            self.config(parameters=parameters)
        else:

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum)
            else:
                self.average_maxhold(spectrum)

            # obw számítás, polinomiálás
            self.calculate_obw()
            self.calculate_highest_level()

            interpolated_freq = self.calculate_highest_level_parabolic()

            self.freq_error = self.calc_frequency_error(interpolated_freq)

            yield dict(time=time.time(), freq_error=self.freq_error, result=self.values, freqs=self.freqs,
                       obw_data=self.obw_data, highest=self.highest)

    def calc_frequency_error(self,  interpolated):
        #the intepolated freq is coming from interpolation function
        self.max_value = -200
        ref_freq = 0
        ref_i = 400
        error_i = 0
        error_freq = 0


        print('ez az interpolated' + str(interpolated))
        #TODO calibrate to the center freq
        self.error_freq = self.center_freq - (interpolated)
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
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact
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
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        first_max_level = 0.0  # init the min level
        second_max_level = 0.0
        first_max_freq = 0
        second_max_freq = 0
        start_freq_max = self.start_freq
        freq_step_max = self.freq_step
        i_max = 0
        i_max_second = 0

        for i, v in enumerate(trac_interpolation):
            if v >= first_max_level:
                first_max_level = v
                first_max_freq = start_freq_max + (i * freq_step_max)
                i_max = i

        # we need determine on which is the upper/downer frequency
        #print('fft new max level and freq:' + str(first_max_level) + ',' + str(first_max_freq))

        for i, v in enumerate(trac_interpolation):
            if (v >= second_max_level and i != i_max):
                second_max_level = v
                second_max_freq = start_freq_max + (i * freq_step_max)
                i_max_second = i

        #print('fft new max level and freq:' + str(second_max_level) + ',' + str(second_max_freq))

        # initialize the lookup tables
        delta_level_corr_lookup = "1.42,1.33,1.23,1.14,1.05,0.97,0.89,0.81,0.74,0.67,0.61,0.55,0.49,0.43,0.38,0.33,0.29,0.25,0.21,0.18,0.14,0.12,0.09,0.07,0.05,0.04,0.02,0.01,0.01,0.00,0.00"  # these corrections are in dB
        delta_freq_corr_lookup = "0.50,0.48,0.47,0.45,0.43,0.41,0.40,0.38,0.36,0.35,0.33,0.31,0.29,0.28,0.26,0.24,0.23,0.21,0.19,0.18,0.16,0.14,0.13,0.11,0.10,0.08,0.06,0.05,0.03,0.02,0.00"  # these corrections are in propagation so we need multiply by the freq_step

        # crate the delta freq lookup table
        delta_level_lookup_part = 0
        delta_level_lookup = ""
        min_diff = 6

        amp_diff = first_max_level - second_max_level

        index = 0
        interpolation_index = 0
        while delta_level_lookup_part <= 6:
            if index == 0:
                delta_level_lookup = str(delta_level_lookup_part)
            else:
                delta_level_lookup = str(delta_level_lookup) + ',' + str(delta_level_lookup_part)
            amp_interpol_diff = amp_diff - delta_level_lookup_part
            if (abs(amp_interpol_diff) <= min_diff):
                min_diff = abs(amp_interpol_diff)
                interpolation_index = index

            delta_level_lookup_part = round(delta_level_lookup_part + 0.1, 2) #TODO probably the 0.2 is not correct
            index = index + 1  # determine the resolution of the lookup tables

        level_correction = float((delta_level_corr_lookup.split(","))[interpolation_index])
        frequency_correction = float(freq_step_max) * (
            float(((delta_freq_corr_lookup.split(","))[interpolation_index])))

        if first_max_freq <= second_max_freq:
            seek_freq = self.highest['seek_freq'] = first_max_freq + frequency_correction
        else:
            seek_freq = self.highest['seek_freq'] = first_max_freq - frequency_correction

        seek_level = self.highest['seek_level'] = first_max_level + level_correction

        self.logger.warning('EK-FFT measured MAX value:' + str(first_max_level))
        self.logger.warning('EK-FFT measured MAX freq:' + str(first_max_freq))
        self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('EK-FFT calculated MAX freq:' + str(seek_freq))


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
        # interpolation end
        return seek_freq_3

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

        self.logger.warning('EK-FFT measured MAX value:' + str(max_level))
        self.logger.warning('EK-FFT measured MAX index+freq:' + str(max_index)+',:'+str(freq_step))
        #self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('EK-FFT calculated MAX freq:' + str(seek_freq))
        #seek freq is a frequency value what we calculate with the interpolation
        return float(seek_freq)
        # interpolation end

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
