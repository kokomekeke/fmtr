import numpy as np

class Fft_functions():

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
        print('CURR spectrum:'+str(spectrum))
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None or v > float(self.values[i]):
                self.values[i] = v

    def calculate_obw(self):
        obw = [None] * self.no_val
        self.trac = [None] * self.no_val
        self.trac=self.values
        act_freq = self.start_freq
        # print(self.no_val)
        # print(len(self.values))
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + float(self.k_fact)
            #print('act fft k fact:'+str(self.k_fact))
            #self.trac[i] = level_dbuv
            act_freq = act_freq + self.freq_step+12500000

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
        self.obw_data['band'] = right_freq - left_freq

    def calculate_obw_normalized(self):
        shift_value=max(self.values) #dBuV
        obw = [None] * len(self.values)
        self.freqs = [None] * len(self.values)
        #self.trac = [None] * self.no_val
        act_freq = self.start_freq
        self.freq_step = self.span / (len(self.values) - 1)


        print('VAL for OBW:'+str(self.values))
        print('CURR shift:'+str(shift_value))

        for i, v in enumerate(self.values):
            self.freqs[i] = act_freq
            act_freq = act_freq + self.freq_step
            obw[i] = v - shift_value

        obw_sum = 0
        print('FREQS:'+str(self.freqs))
        print('NORMALIZED:'+str(obw))

        print('VALID norm level:'+str(max(obw)))
        for i, v in enumerate(self.values):
            obw_value_absolute = 10 ** (float(obw[i]) / 10)  # we ignored the maximum shift, and the result will be the power in mW
            obw_sum += obw_value_absolute  # the result is the sum power on the observed band

        border_value_absolute = obw_sum * (((100 - self.obw) / 2) / 100)  #here calc the sum val of whole pattern

        left_pow = 0.0
        i = 0
        left_freq = 0
        while left_pow < border_value_absolute:
            left_value_absolute = 10 ** (float(obw[i]) / 10)  # we ignored the maximum shift, and the result will be the power in mW
            left_pow += left_value_absolute
            left_freq = self.start_freq + (i * self.freq_step)
            i += 1



        # right frequency calculation
        right_pow = 0.0
        right_freq = 0
        i = self.no_val-1
        while right_pow < border_value_absolute:
            right_value_absolute = 10 ** (float(obw[i]) / 10)  # we ignored the maximum shift, and the result will be the power in mW
            right_pow += right_value_absolute
            right_freq = self.stop_freq - ((self.no_val-1-i) * self.freq_step)
            i -= 1

        print('CURR obw values, left freq:'+str(left_freq)+'right freq:'+str(right_freq))
        self.obw_data['left_freq'] = left_freq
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
            self.highest['seek_freq'] = first_max_freq + frequency_correction
        else:
            self.highest['seek_freq'] = first_max_freq - frequency_correction

        self.highest['seek_level'] = first_max_level+level_correction

        # print('esmb seek level'+str(seek_level))
        # print(seek_freq)

        # interpolation end

    def calculate_highest_level_parabolic(self):
        # TODO this interpolation method is corresponding to 200 page of SMH and mixed with 5 point interpolation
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

    def calculate_highest_level_smh(self):
        # TODO this interpolation method is corresponding to 200 page of SMH
        freq_step = (self.stop_freq - self.start_freq) / (len(self.trac) - 1)
        trac_interpolation = self.trac #only use the trac
        print('CURR trac:'+str(trac_interpolation))
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        (max_level, max_index) = max((v, i) for i, v in enumerate(trac_interpolation))
        self.logger.debug('searched max level:'+str(max_level)+'searched max index:'+str(max_index))
        # TODO carrying out the interpolation
        numerator_sum = 0
        denominator_sum = 0
        for i in range(max_index - 3, max_index + 3, 1):
            print('curr freq in interp:' + str((i * freq_step) + self.start_freq))
            numerator_sum += float(trac_interpolation[i]) * ((i * freq_step) + self.start_freq)
            denominator_sum += float(trac_interpolation[i])

        seek_freq = numerator_sum / denominator_sum

        self.logger.warning('EK-FFT measured MAX value:' + str(max_level))
        self.logger.warning('EK-FFT measured MAX index+freq:' + str(max_index) + ',:' + str(freq_step))
        # self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('EK-FFT calculated MAX freq:' + str(seek_freq))
        # seek freq is a frequency value what we calculate with the interpolation
        # TODO calculate the exact level in the knowledge of the exact frequency
        delta_level_corr_lookup = [1.42, 1.33, 1.23, 1.14, 1.05, 0.97, 0.89, 0.81, 0.74, 0.67, 0.61, 0.55, 0.49, 0.43,
                                   0.38, 0.33, 0.29, 0.25, 0.21, 0.18, 0.14, 0.12, 0.09, 0.07, 0.05, 0.04, 0.02, 0.01,
                                   0.01, 0.00, 0.00, 0.00]  # these corrections are in dB
        delta_freq_corr_lookup = [0.50, 0.48, 0.47, 0.45, 0.43, 0.41, 0.40, 0.38, 0.36, 0.35, 0.33, 0.31, 0.29, 0.28,
                                  0.26, 0.24, 0.23, 0.21, 0.19, 0.18, 0.16, 0.14, 0.13, 0.11, 0.10, 0.08, 0.06, 0.05,
                                  0.03, 0.02,
                                  0.00, 0.00]  # these corrections are in relative so we need multiply by the freq_step
        if float(seek_freq) >= float((max_index * freq_step) + self.start_freq):
            # TODO on the right side
            freq_diff_right = float(seek_freq) - float((max_index * freq_step) + self.start_freq)
            self.logger.warning('EK-FFT right side curr freq diff:' + str(freq_diff_right))
            freq_diff_rel = float(freq_diff_right) / float(freq_step)

        if float(seek_freq) < float((max_index * freq_step) + self.start_freq):
            # TODO on the left side
            freq_diff_left = float((max_index * freq_step) + self.start_freq) - float(seek_freq)
            self.logger.warning('EK-FFT right side curr freq diff:' + str(freq_diff_left))

            freq_diff_rel = float(freq_diff_left) / float(freq_step)
        # TODO if rel freq diff greater than 0.5 let consider the mirrored lookup table
        if freq_diff_rel > 0.5:
            freq_diff_rel = freq_diff_rel - 0.5

        self.logger.warning('EK-FFT rel freq diff:' + str(freq_diff_rel))
        # TODO carry out the interpolation cycle
        print('curr len of lookup:' + str(len(delta_freq_corr_lookup)))
        for i in range(0, len(delta_freq_corr_lookup)-1, 1):
            print('current index:' + str(delta_freq_corr_lookup[i]))
            if (float(freq_diff_rel) <= float(delta_freq_corr_lookup[i])) and (
                float(freq_diff_rel) > float(delta_freq_corr_lookup[i + 1])):
                level_corr = float(delta_level_corr_lookup[i])

        try:
            level_corr=float(level_corr)
        except UnboundLocalError:
            level_corr=0

        self.logger.warning('EK-FFT level corr:' + str(level_corr))
        seek_level = max_level + level_corr

        self.highest['seek_freq'] = seek_freq
        self.highest['seek_level'] = seek_level
        # interpolation end

    def calculate_highest_level_parabolic(self):
        # TODO this interpolation method is corresponding to 200 page of SMH
        freq_step = (self.stop_freq - self.start_freq) / (len(self.trac) - 1)
        trac_interpolation = self.trac #only use the trac
        print('CURR trac:'+str(trac_interpolation))
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        (max_level, max_index) = max((v, i) for i, v in enumerate(trac_interpolation))
        self.logger.debug('searched max level:'+str(max_level)+'searched max index:'+str(max_index))
        # TODO carrying out the interpolation
        numerator_sum = 0
        denominator_sum = 0
        for i in range(max_index - 3, max_index + 3, 1):
            print('curr freq in interp:' + str((i * freq_step) + self.start_freq))
            numerator_sum += float(trac_interpolation[i]) * ((i * freq_step) + self.start_freq)
            denominator_sum += float(trac_interpolation[i])

        seek_freq = numerator_sum / denominator_sum

        self.logger.warning('EK-FFT measured MAX value:' + str(max_level))
        self.logger.warning('EK-FFT measured MAX index+freq:' + str(max_index) + ',:' + str(freq_step))
        # self.logger.warning('EK-FFT calculated MAX value:' + str(seek_level))
        self.logger.warning('EK-FFT calculated MAX freq:' + str(seek_freq))
        # seek freq is a frequency value what we calculate with the interpolation
        # TODO calculate the exact level in the knowledge of the exact frequency
        delta_level_corr_lookup = [1.42, 1.33, 1.23, 1.14, 1.05, 0.97, 0.89, 0.81, 0.74, 0.67, 0.61, 0.55, 0.49, 0.43,
                                   0.38, 0.33, 0.29, 0.25, 0.21, 0.18, 0.14, 0.12, 0.09, 0.07, 0.05, 0.04, 0.02, 0.01,
                                   0.01, 0.00, 0.00, 0.00]  # these corrections are in dB
        delta_freq_corr_lookup = [0.50, 0.48, 0.47, 0.45, 0.43, 0.41, 0.40, 0.38, 0.36, 0.35, 0.33, 0.31, 0.29, 0.28,
                                  0.26, 0.24, 0.23, 0.21, 0.19, 0.18, 0.16, 0.14, 0.13, 0.11, 0.10, 0.08, 0.06, 0.05,
                                  0.03, 0.02,
                                  0.00, 0.00]  # these corrections are in relative so we need multiply by the freq_step
        if float(seek_freq) >= float((max_index * freq_step) + self.start_freq):
            # TODO on the right side
            freq_diff_right = float(seek_freq) - float((max_index * freq_step) + self.start_freq)
            self.logger.warning('EK-FFT right side curr freq diff:' + str(freq_diff_right))
            freq_diff_rel = float(freq_diff_right) / float(freq_step)

        if float(seek_freq) < float((max_index * freq_step) + self.start_freq):
            # TODO on the left side
            freq_diff_left = float((max_index * freq_step) + self.start_freq) - float(seek_freq)
            self.logger.warning('EK-FFT right side curr freq diff:' + str(freq_diff_left))

            freq_diff_rel = float(freq_diff_left) / float(freq_step)
        # TODO if rel freq diff greater than 0.5 let consider the mirrored lookup table
        if freq_diff_rel > 0.5:
            freq_diff_rel = freq_diff_rel - 0.5

        self.logger.warning('EK-FFT rel freq diff:' + str(freq_diff_rel))
        # TODO carry out the interpolation cycle
        print('curr len of lookup:' + str(len(delta_freq_corr_lookup)))
        for i in range(0, len(delta_freq_corr_lookup)-1, 1):
            print('current index:' + str(delta_freq_corr_lookup[i]))
            if (float(freq_diff_rel) <= float(delta_freq_corr_lookup[i])) and (
                float(freq_diff_rel) > float(delta_freq_corr_lookup[i + 1])):
                level_corr = float(delta_level_corr_lookup[i])

        try:
            level_corr=float(level_corr)
        except UnboundLocalError:
            level_corr=0

        self.logger.warning('EK-FFT level corr:' + str(level_corr))
        seek_level = max_level + level_corr

        self.highest['seek_freq'] = seek_freq
        self.highest['seek_level'] = seek_level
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

    def calculate_right_lev(self):
        print('curr values:' + str(self.values))
        obw = [None] * len(self.values)
        print('curr len of val:' + str(len(self.values)))
        self.trac = [None] * len(self.values)
        self.freqs = [None] * len(self.values)
        act_freq = self.start_freq
        # print(self.no_val)
        # print(len(self.values))
        self.logger.debug('data req obw:' + str(self.values))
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