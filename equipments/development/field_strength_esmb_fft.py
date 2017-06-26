from equipments.equipment_base import *
from pyvisa import  constants


@kernel.service_decorator('field_strength_esmb_fft_eq')
class EquipmentFieldStrengthESMBFFT(Equipment):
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

    def measure(self, parameters):
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_time_f', 'avg_mode_f', 'dem_f', 'bw_f', 'divider_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f', 'k_factor'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])

        start = datetime.datetime.now().timestamp()
        while datetime.datetime.now().timestamp() - start < int(parameters['avg_time_f']):
            spectrum = '-116.70E+00,-118.07E+00,-120.25E+00,-119.46E+00,-118.78E+00,-118.35E+00,-118.67E+00,-120.78E+00,-117.43E+00,-103.56E+00,-102.35E+00,-112.32E+00,-119.19E+00,-119.89E+00,-119.19E+00,-119.49E+00,-118.27E+00,-120.00E+00,-119.83E+00,-118.35E+00,-117.53E+00,-120.30E+00,-120.97E+00,-120.01E+00,-117.88E+00,-117.85E+00,-119.02E+00,-119.48E+00,-119.42E+00,-118.03E+00,-119.40E+00,-120.83E+00,-122.48E+00,-120.00E+00,-117.57E+00,-116.48E+00,-121.41E+00,-119.29E+00,-117.64E+00,-117.67E+00,-116.87E+00,-112.52E+00,-104.38E+00,-108.07E+00,-115.28E+00,-115.46E+00,-117.39E+00,-118.47E+00,-119.78E+00,-116.53E+00,-116.70E+00,-119.23E+00,-118.48E+00,-115.77E+00,-114.39E+00,-114.79E+00,-115.27E+00,-118.57E+00,-117.57E+00,-116.61E+00,-117.49E+00,-117.87E+00,-117.61E+00,-118.61E+00,-115.73E+00,-115.96E+00,-119.07E+00,-119.09E+00,-118.18E+00,-116.37E+00,-117.45E+00,-117.11E+00,-116.85E+00,-117.86E+00,-115.67E+00,-115.08E+00,-117.50E+00,-116.80E+00,-114.91E+00,-108.10E+00,-101.37E+00,-105.20E+00,-118.88E+00,-115.21E+00,-114.31E+00,-116.80E+00,-116.09E+00,-112.77E+00,-113.10E+00,-113.41E+00,-114.60E+00,-115.40E+00,-114.54E+00,-113.77E+00,-117.85E+00,-116.03E+00,-115.07E+00,-114.12E+00,-115.08E+00,-114.05E+00,-116.24E+00,-117.83E+00,-115.25E+00,-116.27E+00,-115.62E+00,-115.80E+00,-116.17E+00,-114.82E+00,-111.39E+00,-113.13E+00,-114.02E+00,-114.95E+00,-114.47E+00,-114.24E+00,-112.87E+00,-115.33E+00,-114.35E+00,-113.82E+00,-114.80E+00,-113.61E+00,-112.01E+00,-112.89E+00,-115.56E+00,-116.41E+00,-117.50E+00,-116.09E+00,-115.49E+00,-114.98E+00,-112.68E+00,-110.80E+00,-111.36E+00,-107.80E+00,-108.42E+00,-113.01E+00,-111.80E+00,-113.68E+00,-114.17E+00,-112.14E+00,-111.56E+00,-107.03E+00,-104.62E+00,-109.09E+00,-113.73E+00,-113.65E+00,-112.77E+00,-111.85E+00,-110.95E+00,-112.87E+00,-114.61E+00,-114.66E+00,-112.22E+00,-113.05E+00,-111.54E+00,-109.13E+00,-108.77E+00,-109.57E+00,-108.86E+00,-109.53E+00,-110.22E+00,-109.87E+00,-110.67E+00,-110.58E+00,-111.05E+00,-111.66E+00,-109.62E+00,-100.57E+00,-97.726E+00,-103.84E+00,-110.57E+00,-111.17E+00,-111.01E+00,-109.82E+00,-107.62E+00,-108.84E+00,-108.84E+00,-106.76E+00,-107.82E+00,-110.50E+00,-111.91E+00,-109.54E+00,-108.50E+00,-108.75E+00,-108.06E+00,-108.48E+00,-109.08E+00,-109.62E+00,-109.63E+00,-109.46E+00,-106.71E+00,-106.24E+00,-110.41E+00,-109.51E+00,-108.77E+00,-107.21E+00,-105.47E+00,-107.28E+00,-107.14E+00,-107.42E+00,-107.99E+00,-105.68E+00,-105.91E+00,-107.61E+00,-110.41E+00,-108.39E+00,-106.81E+00,-105.53E+00,-106.88E+00,-104.50E+00,-107.42E+00,-107.88E+00,-107.62E+00,-104.46E+00,-104.26E+00,-106.86E+00,-107.16E+00,-107.01E+00,-105.81E+00,-107.70E+00,-107.16E+00,-104.75E+00,-86.410E+00,-78.602E+00,-82.948E+00,-106.40E+00,-107.06E+00,-105.94E+00,-104.93E+00,-102.31E+00,-103.27E+00,-103.38E+00,-104.52E+00,-107.15E+00,-105.50E+00,-105.19E+00,-102.63E+00,-104.23E+00,-103.14E+00,-104.35E+00,-103.23E+00,-100.07E+00,-95.021E+00,-99.575E+00,-107.08E+00,-106.35E+00,-101.41E+00,-101.04E+00,-103.64E+00,-104.20E+00,-103.74E+00,-102.56E+00,-105.70E+00,-105.93E+00,-103.90E+00,-102.19E+00,-100.67E+00,-101.17E+00,-100.67E+00,-100.44E+00,-99.643E+00,-99.369E+00,-99.847E+00,-98.180E+00,-100.48E+00,-97.984E+00,-98.760E+00,-97.082E+00,-96.274E+00,-97.154E+00,-97.285E+00,-97.072E+00,-95.686E+00,-96.282E+00,-99.416E+00,-99.023E+00,-97.757E+00,-96.224E+00,-95.636E+00,-97.971E+00,-96.330E+00,-96.540E+00,-95.788E+00,-96.154E+00,-96.387E+00,-95.271E+00,-96.109E+00,-95.302E+00,-97.089E+00,-97.007E+00,-94.856E+00,-93.735E+00,-92.507E+00,-93.927E+00,-95.890E+00,-94.996E+00,-90.842E+00,-90.046E+00,-91.196E+00,-93.612E+00,-94.272E+00,-90.933E+00,-90.044E+00,-92.877E+00,-91.229E+00,-88.723E+00,-92.324E+00,-91.601E+00,-91.240E+00,-90.458E+00,-89.790E+00,-91.462E+00,-91.236E+00,-90.511E+00,-90.237E+00,-88.479E+00,-89.149E+00,-87.888E+00,-86.508E+00,-85.978E+00,-86.857E+00,-87.391E+00,-88.611E+00,-86.582E+00,-89.334E+00,-86.644E+00,-89.138E+00,-89.196E+00,-86.192E+00,-86.313E+00,-85.057E+00,-85.451E+00,-85.303E+00,-86.714E+00,-83.374E+00,-81.781E+00,-83.610E+00,-83.634E+00,-80.972E+00,-81.192E+00,-81.205E+00,-79.941E+00,-78.468E+00,-78.112E+00,-77.615E+00,-78.991E+00,-79.549E+00,-76.805E+00,-75.313E+00,-75.796E+00,-77.540E+00,-78.633E+00,-76.448E+00,-77.245E+00,-77.728E+00,-75.586E+00,-74.120E+00,-72.664E+00,-73.070E+00,-77.416E+00,-76.869E+00,-73.921E+00,-74.197E+00,-76.402E+00,-77.046E+00,-76.383E+00,-75.687E+00,-75.324E+00,-75.003E+00,-78.221E+00,-76.608E+00,-77.178E+00,-78.842E+00,-77.685E+00,-77.083E+00,-76.955E+00,-79.704E+00,-79.067E+00,-81.223E+00,-78.953E+00,-78.105E+00,-79.616E+00,-78.982E+00,-78.860E+00,-77.083E+00,-78.846E+00,-81.399E+00,-78.800E+00,-80.835E+00,-80.969E+00,-82.581E+00,-82.170E+00,-83.480E+00,-80.263E+00,-80.861E+00,-83.349E+00,-83.841E+00,-80.962E+00,-82.511E+00,-82.704E+00,-77.183E+00,-48.717E+00,-41.125E+00,-45.656E+00,-73.313E+00,-82.412E+00,-82.338E+00,-81.160E+00,-81.683E+00,-83.382E+00,-80.760E+00,-79.254E+00,-83.434E+00,-82.386E+00,-82.128E+00,-80.769E+00,-81.269E+00,-79.254E+00,-80.492E+00,-80.193E+00,-76.926E+00,-77.654E+00,-78.829E+00,-79.531E+00,-78.720E+00,-78.109E+00,-81.781E+00,-79.300E+00,-79.871E+00,-78.011E+00,-77.069E+00,-77.810E+00,-79.102E+00,-77.905E+00,-76.874E+00,-78.117E+00,-76.666E+00,-75.175E+00,-75.874E+00,-75.814E+00,-76.728E+00,-77.091E+00,-74.340E+00,-73.926E+00,-75.960E+00,-77.678E+00,-73.668E+00,-72.195E+00,-73.795E+00,-75.000E+00,-76.921E+00,-77.997E+00,-76.318E+00,-78.074E+00,-78.052E+00,-75.928E+00,-75.715E+00,-76.299E+00,-79.096E+00,-79.483E+00,-77.697E+00,-77.696E+00,-78.263E+00,-80.069E+00,-80.975E+00,-79.996E+00,-80.934E+00,-83.088E+00,-84.555E+00,-82.089E+00,-82.724E+00,-85.959E+00,-86.093E+00,-84.974E+00,-83.973E+00,-85.728E+00,-86.505E+00,-87.780E+00,-91.410E+00,-87.269E+00,-88.851E+00,-87.817E+00,-87.858E+00,-87.654E+00,-86.761E+00,-86.054E+00,-86.451E+00,-87.198E+00,-88.527E+00,-88.755E+00,-89.545E+00,-89.780E+00,-90.879E+00,-91.033E+00,-89.148E+00,-90.474E+00,-91.011E+00,-89.643E+00,-91.233E+00,-89.811E+00,-89.537E+00,-93.892E+00,-91.702E+00,-90.801E+00,-91.666E+00,-91.458E+00,-92.993E+00,-93.126E+00,-92.244E+00,-94.974E+00,-96.405E+00,-94.821E+00,-93.774E+00,-94.110E+00,-95.925E+00,-97.247E+00,-96.611E+00,-95.836E+00,-96.719E+00,-96.422E+00,-100.54E+00,-100.09E+00,-96.142E+00,-96.567E+00,-98.350E+00,-97.193E+00,-96.358E+00,-94.721E+00,-96.489E+00,-97.526E+00,-96.129E+00,-95.390E+00,-94.399E+00,-95.050E+00,-97.474E+00,-100.13E+00,-98.565E+00,-99.449E+00,-98.845E+00,-99.246E+00,-101.00E+00,-98.464E+00,-98.464E+00,-101.58E+00,-100.48E+00,-101.60E+00,-101.70E+00,-100.52E+00,-101.06E+00,-104.03E+00,-105.27E+00,-102.70E+00,-105.38E+00,-103.19E+00,-102.28E+00,-102.26E+00,-104.05E+00,-103.96E+00,-100.78E+00,-102.99E+00,-108.01E+00,-103.30E+00,-96.008E+00,-99.518E+00,-102.78E+00,-105.85E+00,-104.98E+00,-104.29E+00,-104.43E+00,-104.61E+00,-105.04E+00,-104.19E+00,-105.69E+00,-105.43E+00,-103.84E+00,-103.53E+00,-104.13E+00,-106.37E+00,-105.88E+00,-106.05E+00,-85.952E+00,-78.503E+00,-83.162E+00,-104.99E+00,-105.06E+00,-106.67E+00,-106.57E+00,-105.51E+00,-105.83E+00,-105.64E+00,-107.94E+00,-105.30E+00,-107.07E+00,-107.99E+00,-107.76E+00,-105.64E+00,-107.32E+00,-106.90E+00,-107.28E+00,-107.45E+00,-108.57E+00,-108.40E+00,-105.65E+00,-104.47E+00,-105.90E+00,-107.97E+00,-106.94E+00,-105.44E+00,-107.23E+00,-109.30E+00,-109.55E+00,-107.57E+00,-105.88E+00,-107.89E+00,-106.68E+00,-107.79E+00,-108.18E+00,-107.17E+00,-107.85E+00,-109.20E+00,-110.22E+00,-107.73E+00,-107.14E+00,-111.26E+00,-112.57E+00,-106.99E+00,-105.76E+00,-110.83E+00,-108.32E+00,-108.56E+00,-109.64E+00,-110.70E+00,-111.27E+00,-110.79E+00,-105.95E+00,-105.93E+00,-99.558E+00,-99.369E+00,-108.35E+00,-110.10E+00,-109.35E+00,-111.74E+00,-111.70E+00,-111.69E+00,-110.58E+00,-110.04E+00,-108.84E+00,-108.68E+00,-107.97E+00,-108.23E+00,-112.25E+00,-112.05E+00,-112.07E+00,-112.68E+00,-113.56E+00,-112.03E+00,-110.69E+00,-112.48E+00,-113.68E+00,-111.87E+00,-112.04E+00,-110.28E+00,-104.95E+00,-105.53E+00,-109.90E+00,-113.22E+00,-113.27E+00,-112.07E+00,-110.58E+00,-111.26E+00,-110.12E+00,-108.52E+00,-110.80E+00,-111.47E+00,-113.86E+00,-116.36E+00,-117.00E+00,-115.33E+00,-115.08E+00,-116.32E+00,-116.37E+00,-114.93E+00,-114.95E+00,-112.95E+00,-114.94E+00,-113.45E+00,-113.56E+00,-116.05E+00,-113.43E+00,-113.98E+00,-116.19E+00,-114.48E+00,-113.02E+00,-111.89E+00,-110.80E+00,-112.02E+00,-117.71E+00,-116.60E+00,-114.46E+00,-113.69E+00,-114.02E+00,-116.38E+00,-116.49E+00,-113.61E+00,-114.80E+00,-114.39E+00,-114.38E+00,-116.22E+00,-118.86E+00,-113.54E+00,-112.97E+00,-114.75E+00,-113.31E+00,-113.85E+00,-114.53E+00,-113.34E+00,-114.52E+00,-117.31E+00,-115.79E+00,-115.63E+00,-118.63E+00,-107.52E+00,-101.30E+00,-105.65E+00,-115.08E+00,-116.42E+00,-117.10E+00,-114.66E+00,-115.38E+00,-118.36E+00,-116.87E+00,-116.45E+00,-119.30E+00,-118.48E+00,-118.95E+00,-118.66E+00,-119.01E+00,-115.42E+00,-114.63E+00,-117.75E+00,-116.62E+00,-118.04E+00,-117.55E+00,-117.52E+00,-116.75E+00,-118.04E+00,-116.94E+00,-116.17E+00,-115.07E+00,-116.21E+00,-118.32E+00,-119.16E+00,-116.95E+00,-116.92E+00,-118.58E+00,-119.37E+00,-118.27E+00,-117.35E+00,-116.07E+00,-111.47E+00,-105.28E+00,-110.76E+00,-117.51E+00,-116.21E+00,-117.71E+00,-117.45E+00,-120.99E+00,-118.28E+00,-118.09E+00,-120.09E+00,-122.62E+00,-121.31E+00,-119.21E+00,-119.62E+00,-118.69E+00,-118.71E+00,-118.38E+00,-118.74E+00,-118.37E+00,-119.55E+00,-120.02E+00,-121.55E+00,-117.67E+00,-118.38E+00,-120.83E+00,-121.71E+00,-120.08E+00,-119.09E+00,-119.21E+00,-119.08E+00,-118.48E+00,-115.50E+00,-103.48E+00,-102.20E+00,-113.23E+00,-120.18E+00,-119.73E+00,-120.16E+00,-119.46E+00,-120.01E+00,-122.73E+00,-119.08E+00,-115.48E+00'
            spectrum = spectrum.split(",")
            # print('s2', spectrum)

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum)
            else:
                self.average_maxhold(spectrum)

            # obw számítás, polinomiálás
            self.calculate_obw()
            self.calculate_highest_level()

            yield dict(result=self.values, freqs=self.freqs, obw_data=self.obw_data, highest=self.highest)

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
        self.trac = [None] * self.no_val
        act_freq = self.start_freq
        for i, v in enumerate(self.values):
            level = v
            level_dbuv = level + 107
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact
            # print(i, act_freq, level_dbm)

            act_freq = act_freq + self.freq_step

        obw_sum = 0
        for i, v in enumerate(self.values):
            obw_value_mw = 10 ** (obw[i] / 10) # TODO 10-el nem jó :) # we ignored the maximum shift, and the result will be the power in mW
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

        seek_resolution = 10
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
        self.highest['seek_freq'] = seek_freq
        print(seek_level)
        print(seek_freq)

        # interpolation end
