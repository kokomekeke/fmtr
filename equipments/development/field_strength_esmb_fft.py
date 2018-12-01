import datetime

from equipments.equipment_base import Equipment, kernel
import time
import numpy as np
from pyvisa import constants
from equipments.development import gaussian_distribution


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
    esmb_measure = None
    amp_k_fact=0
    mixer_fact=0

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
            'esmb_fft_mixer',
            'k_factor',
            'obw'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_time = float(parameters['avg_no_f'])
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
        self.obw = float(parameters['obw'])

        self.init_results(self.no_val)

    def init_results(self, no_val):
        self.no_val = no_val
        self.freq_step = self.span / no_val
        self.values = [None] * no_val
        self.freqs = [None] * no_val
        self.sums = [0] * no_val

    def measure(self, parameters, esmb_measure):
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

        start = datetime.datetime.now().timestamp()
        first_run = True
        while datetime.datetime.now().timestamp() - start < int(parameters['avg_no_f']):
            # spectrum = '-111.95E+00,-112.90E+00,-112.05E+00,-113.05E+00,-114.07E+00,-113.86E+00,-113.64E+00,-114.15E+00,-114.32E+00,-115.49E+00,-110.21E+00,-101.52E+00,-102.60E+00,-110.88E+00,-113.55E+00,-113.28E+00,-114.41E+00,-112.72E+00,-112.37E+00,-112.50E+00,-111.48E+00,-112.90E+00,-112.87E+00,-113.51E+00,-113.59E+00,-112.08E+00,-112.39E+00,-113.25E+00,-114.26E+00,-113.73E+00,-115.12E+00,-114.27E+00,-114.22E+00,-114.70E+00,-113.34E+00,-112.92E+00,-111.44E+00,-111.70E+00,-112.09E+00,-112.09E+00,-112.87E+00,-109.06E+00,-103.18E+00,-106.27E+00,-112.40E+00,-111.85E+00,-111.31E+00,-111.50E+00,-112.09E+00,-112.53E+00,-112.61E+00,-114.30E+00,-111.50E+00,-110.83E+00,-110.74E+00,-110.61E+00,-111.92E+00,-112.65E+00,-111.01E+00,-111.84E+00,-111.55E+00,-112.06E+00,-111.90E+00,-112.48E+00,-111.35E+00,-109.96E+00,-110.60E+00,-111.73E+00,-112.82E+00,-111.76E+00,-111.57E+00,-110.43E+00,-110.99E+00,-111.26E+00,-110.58E+00,-110.81E+00,-110.85E+00,-111.41E+00,-111.01E+00,-107.14E+00,-101.63E+00,-106.86E+00,-113.41E+00,-112.45E+00,-112.87E+00,-109.92E+00,-109.47E+00,-110.76E+00,-111.02E+00,-110.79E+00,-110.90E+00,-110.44E+00,-111.29E+00,-111.66E+00,-111.65E+00,-111.99E+00,-110.31E+00,-109.48E+00,-109.99E+00,-109.03E+00,-109.43E+00,-112.52E+00,-112.74E+00,-110.05E+00,-109.96E+00,-111.26E+00,-110.07E+00,-108.35E+00,-108.03E+00,-108.62E+00,-108.93E+00,-110.04E+00,-110.63E+00,-108.97E+00,-109.52E+00,-109.93E+00,-109.07E+00,-110.47E+00,-110.15E+00,-109.51E+00,-109.88E+00,-111.45E+00,-111.08E+00,-110.05E+00,-108.40E+00,-107.90E+00,-107.98E+00,-108.41E+00,-108.80E+00,-107.97E+00,-108.13E+00,-105.69E+00,-105.41E+00,-107.14E+00,-107.55E+00,-107.59E+00,-108.95E+00,-107.66E+00,-106.58E+00,-107.51E+00,-107.87E+00,-108.05E+00,-108.28E+00,-107.43E+00,-103.73E+00,-104.87E+00,-108.80E+00,-109.63E+00,-109.19E+00,-107.45E+00,-106.30E+00,-108.33E+00,-109.64E+00,-107.23E+00,-105.24E+00,-105.98E+00,-107.58E+00,-108.11E+00,-105.72E+00,-107.18E+00,-107.39E+00,-106.12E+00,-106.56E+00,-106.57E+00,-107.46E+00,-107.89E+00,-101.80E+00,-98.131E+00,-103.25E+00,-106.78E+00,-105.15E+00,-105.65E+00,-104.95E+00,-105.98E+00,-106.18E+00,-105.23E+00,-104.75E+00,-104.96E+00,-106.23E+00,-104.89E+00,-103.18E+00,-103.84E+00,-104.51E+00,-104.72E+00,-104.55E+00,-104.15E+00,-104.34E+00,-105.91E+00,-105.80E+00,-105.81E+00,-106.58E+00,-105.46E+00,-105.36E+00,-107.13E+00,-106.43E+00,-105.21E+00,-103.18E+00,-104.68E+00,-104.09E+00,-103.15E+00,-103.52E+00,-104.77E+00,-105.27E+00,-104.57E+00,-106.57E+00,-105.73E+00,-103.94E+00,-103.86E+00,-105.37E+00,-106.78E+00,-105.14E+00,-104.27E+00,-103.82E+00,-103.50E+00,-102.93E+00,-103.25E+00,-102.94E+00,-101.97E+00,-101.20E+00,-102.33E+00,-86.112E+00,-78.464E+00,-82.695E+00,-102.94E+00,-101.08E+00,-101.29E+00,-101.94E+00,-102.10E+00,-103.44E+00,-103.79E+00,-102.02E+00,-100.46E+00,-101.97E+00,-101.64E+00,-101.65E+00,-102.59E+00,-104.01E+00,-102.96E+00,-100.87E+00,-99.808E+00,-94.297E+00,-97.857E+00,-100.60E+00,-100.93E+00,-99.731E+00,-99.352E+00,-101.33E+00,-99.154E+00,-100.71E+00,-101.31E+00,-100.55E+00,-99.044E+00,-99.173E+00,-100.96E+00,-101.70E+00,-101.88E+00,-100.98E+00,-99.381E+00,-100.23E+00,-98.728E+00,-98.283E+00,-99.482E+00,-98.931E+00,-97.604E+00,-97.033E+00,-98.629E+00,-97.598E+00,-97.517E+00,-97.660E+00,-97.055E+00,-98.171E+00,-97.074E+00,-95.881E+00,-95.925E+00,-97.040E+00,-97.001E+00,-95.073E+00,-95.477E+00,-97.019E+00,-96.412E+00,-96.281E+00,-95.607E+00,-94.939E+00,-94.884E+00,-94.213E+00,-94.969E+00,-94.804E+00,-93.098E+00,-91.821E+00,-92.732E+00,-93.937E+00,-94.473E+00,-92.633E+00,-91.920E+00,-92.441E+00,-93.309E+00,-94.117E+00,-93.342E+00,-93.339E+00,-93.119E+00,-91.444E+00,-92.298E+00,-92.390E+00,-92.722E+00,-90.858E+00,-90.748E+00,-92.138E+00,-91.025E+00,-90.351E+00,-90.396E+00,-90.207E+00,-88.489E+00,-87.149E+00,-87.580E+00,-87.746E+00,-86.475E+00,-88.402E+00,-88.001E+00,-87.422E+00,-86.521E+00,-85.929E+00,-87.379E+00,-86.303E+00,-86.350E+00,-87.019E+00,-86.005E+00,-85.302E+00,-85.497E+00,-85.235E+00,-85.413E+00,-84.514E+00,-83.493E+00,-82.117E+00,-81.058E+00,-80.565E+00,-81.417E+00,-80.761E+00,-79.610E+00,-80.442E+00,-79.713E+00,-79.426E+00,-78.967E+00,-78.216E+00,-78.439E+00,-77.916E+00,-76.039E+00,-76.890E+00,-76.360E+00,-75.439E+00,-75.375E+00,-75.663E+00,-73.942E+00,-76.403E+00,-74.714E+00,-74.500E+00,-75.693E+00,-74.125E+00,-75.585E+00,-75.734E+00,-74.613E+00,-75.788E+00,-75.235E+00,-74.697E+00,-73.803E+00,-74.265E+00,-75.525E+00,-77.456E+00,-77.907E+00,-77.874E+00,-76.660E+00,-75.375E+00,-75.483E+00,-77.962E+00,-78.301E+00,-78.284E+00,-78.341E+00,-80.178E+00,-80.236E+00,-77.414E+00,-76.403E+00,-76.691E+00,-78.602E+00,-79.959E+00,-79.086E+00,-78.510E+00,-79.477E+00,-79.551E+00,-80.277E+00,-80.381E+00,-80.625E+00,-80.301E+00,-81.117E+00,-81.798E+00,-82.612E+00,-81.681E+00,-80.947E+00,-83.178E+00,-81.773E+00,-78.343E+00,-48.225E+00,-40.859E+00,-45.586E+00,-75.024E+00,-81.229E+00,-83.710E+00,-81.013E+00,-81.258E+00,-82.199E+00,-81.741E+00,-81.383E+00,-80.876E+00,-81.457E+00,-81.014E+00,-80.130E+00,-80.118E+00,-79.544E+00,-78.928E+00,-79.376E+00,-80.793E+00,-79.296E+00,-77.357E+00,-76.801E+00,-77.378E+00,-79.432E+00,-80.348E+00,-78.281E+00,-78.129E+00,-78.586E+00,-78.397E+00,-76.001E+00,-75.189E+00,-76.397E+00,-77.881E+00,-77.944E+00,-77.652E+00,-75.318E+00,-74.172E+00,-73.933E+00,-74.589E+00,-75.183E+00,-76.371E+00,-75.093E+00,-75.737E+00,-76.140E+00,-74.397E+00,-75.193E+00,-75.158E+00,-74.065E+00,-76.682E+00,-74.054E+00,-75.213E+00,-75.283E+00,-75.333E+00,-75.841E+00,-76.978E+00,-76.023E+00,-77.435E+00,-78.519E+00,-78.184E+00,-78.757E+00,-79.289E+00,-79.621E+00,-80.466E+00,-79.774E+00,-80.170E+00,-81.562E+00,-80.785E+00,-80.650E+00,-81.141E+00,-83.114E+00,-84.366E+00,-84.679E+00,-84.386E+00,-85.271E+00,-85.533E+00,-85.560E+00,-87.020E+00,-86.184E+00,-85.961E+00,-86.955E+00,-85.054E+00,-85.772E+00,-86.720E+00,-86.663E+00,-88.049E+00,-87.578E+00,-87.648E+00,-88.687E+00,-87.736E+00,-89.007E+00,-90.270E+00,-91.271E+00,-90.394E+00,-91.278E+00,-92.369E+00,-91.363E+00,-91.496E+00,-93.334E+00,-92.472E+00,-91.664E+00,-91.102E+00,-92.623E+00,-92.720E+00,-93.629E+00,-92.035E+00,-92.682E+00,-94.071E+00,-92.710E+00,-92.481E+00,-92.894E+00,-93.385E+00,-92.554E+00,-92.559E+00,-93.071E+00,-93.951E+00,-94.285E+00,-93.411E+00,-94.927E+00,-95.270E+00,-94.822E+00,-95.744E+00,-95.436E+00,-96.641E+00,-97.475E+00,-96.024E+00,-97.305E+00,-95.962E+00,-95.761E+00,-94.763E+00,-95.742E+00,-97.969E+00,-97.112E+00,-98.279E+00,-97.415E+00,-98.048E+00,-99.219E+00,-97.786E+00,-97.814E+00,-99.872E+00,-99.295E+00,-99.015E+00,-99.786E+00,-101.24E+00,-100.31E+00,-101.22E+00,-101.41E+00,-100.84E+00,-100.88E+00,-98.793E+00,-98.222E+00,-100.42E+00,-101.20E+00,-100.81E+00,-98.704E+00,-99.477E+00,-100.14E+00,-98.876E+00,-101.21E+00,-101.08E+00,-98.334E+00,-93.981E+00,-97.354E+00,-100.43E+00,-101.63E+00,-103.56E+00,-103.15E+00,-102.77E+00,-102.62E+00,-102.63E+00,-100.73E+00,-102.15E+00,-103.60E+00,-104.09E+00,-102.69E+00,-102.13E+00,-102.10E+00,-101.04E+00,-102.89E+00,-85.137E+00,-78.366E+00,-83.484E+00,-101.90E+00,-101.55E+00,-101.42E+00,-102.02E+00,-103.49E+00,-103.81E+00,-103.57E+00,-103.00E+00,-103.37E+00,-105.05E+00,-106.38E+00,-105.45E+00,-104.41E+00,-103.11E+00,-104.55E+00,-106.31E+00,-104.09E+00,-104.39E+00,-105.56E+00,-103.59E+00,-102.79E+00,-102.66E+00,-104.83E+00,-104.40E+00,-104.63E+00,-105.14E+00,-106.38E+00,-105.38E+00,-106.24E+00,-106.40E+00,-105.19E+00,-103.99E+00,-105.31E+00,-105.19E+00,-104.88E+00,-105.74E+00,-106.74E+00,-106.19E+00,-104.41E+00,-104.36E+00,-107.08E+00,-106.45E+00,-104.69E+00,-105.31E+00,-106.47E+00,-105.45E+00,-106.23E+00,-105.69E+00,-105.98E+00,-107.07E+00,-107.16E+00,-102.64E+00,-97.461E+00,-99.779E+00,-107.98E+00,-107.60E+00,-108.25E+00,-107.13E+00,-106.69E+00,-106.22E+00,-107.12E+00,-107.28E+00,-107.49E+00,-107.64E+00,-106.26E+00,-104.94E+00,-106.18E+00,-108.70E+00,-108.76E+00,-106.64E+00,-107.27E+00,-108.66E+00,-109.12E+00,-109.99E+00,-105.50E+00,-103.24E+00,-106.46E+00,-109.55E+00,-108.23E+00,-107.56E+00,-107.21E+00,-106.81E+00,-107.22E+00,-107.31E+00,-107.28E+00,-107.96E+00,-107.15E+00,-106.03E+00,-104.86E+00,-107.23E+00,-107.41E+00,-108.27E+00,-108.70E+00,-108.17E+00,-107.85E+00,-108.08E+00,-109.46E+00,-110.50E+00,-111.39E+00,-109.95E+00,-109.76E+00,-110.59E+00,-110.24E+00,-109.44E+00,-110.26E+00,-110.30E+00,-108.34E+00,-110.43E+00,-109.96E+00,-108.94E+00,-108.93E+00,-108.31E+00,-108.37E+00,-109.65E+00,-110.25E+00,-110.02E+00,-109.95E+00,-111.76E+00,-113.03E+00,-109.38E+00,-108.94E+00,-109.71E+00,-109.58E+00,-109.94E+00,-112.44E+00,-111.30E+00,-110.57E+00,-111.03E+00,-110.82E+00,-110.39E+00,-109.68E+00,-110.07E+00,-110.78E+00,-110.51E+00,-110.09E+00,-112.21E+00,-113.50E+00,-113.78E+00,-109.11E+00,-101.83E+00,-105.30E+00,-111.13E+00,-110.63E+00,-111.16E+00,-110.73E+00,-111.12E+00,-111.13E+00,-111.29E+00,-111.13E+00,-111.83E+00,-111.38E+00,-112.56E+00,-111.82E+00,-111.18E+00,-110.27E+00,-111.02E+00,-112.58E+00,-111.55E+00,-111.96E+00,-111.30E+00,-112.29E+00,-111.27E+00,-112.35E+00,-111.85E+00,-110.33E+00,-111.03E+00,-111.15E+00,-110.91E+00,-113.31E+00,-112.58E+00,-112.64E+00,-112.53E+00,-111.89E+00,-111.68E+00,-111.29E+00,-111.91E+00,-108.36E+00,-103.65E+00,-107.97E+00,-113.18E+00,-111.76E+00,-111.54E+00,-111.87E+00,-111.54E+00,-113.54E+00,-112.13E+00,-113.74E+00,-114.47E+00,-114.27E+00,-114.96E+00,-113.55E+00,-114.33E+00,-113.93E+00,-112.91E+00,-112.20E+00,-113.27E+00,-113.53E+00,-113.61E+00,-113.38E+00,-111.17E+00,-111.92E+00,-113.04E+00,-112.85E+00,-113.89E+00,-113.56E+00,-113.37E+00,-111.28E+00,-103.94E+00,-101.02E+00,-107.63E+00,-114.29E+00,-114.34E+00,-113.91E+00,-113.54E+00,-114.11E+00,-113.46E+00,-112.58E+00,-112.17E+00,-112.87E+00,-112.43E+00'
            #spectrum = '-111.95E+00,-112.90E+00,-112.05E+00,-113.05E+00,-114.07E+00,-113.86E+00,-113.64E+00,-114.15E+00,-114.32E+00,-115.49E+00,-110.21E+00,-101.52E+00,-102.60E+00,-110.88E+00,-113.55E+00,-113.28E+00,-114.41E+00,-112.72E+00,-112.37E+00,-112.50E+00,-111.48E+00,-112.90E+00,-112.87E+00,-113.51E+00,-113.59E+00,-112.08E+00,-112.39E+00,-113.25E+00,-114.26E+00,-113.73E+00,-115.12E+00,-114.27E+00,-114.22E+00,-114.70E+00,-113.34E+00,-112.92E+00,-111.44E+00,-111.70E+00,-112.09E+00,-112.09E+00,-112.87E+00,-109.06E+00,-103.18E+00,-106.27E+00,-112.40E+00,-111.85E+00,-111.31E+00,-111.50E+00,-112.09E+00,-112.53E+00,-112.61E+00,-114.30E+00,-111.50E+00,-110.83E+00,-110.74E+00,-110.61E+00,-111.92E+00,-112.65E+00,-111.01E+00,-111.84E+00,-111.55E+00,-112.06E+00,-111.90E+00,-112.48E+00,-111.35E+00,-109.96E+00,-110.60E+00,-111.73E+00,-112.82E+00,-111.76E+00,-111.57E+00,-110.43E+00,-110.99E+00,-111.26E+00,-110.58E+00,-110.81E+00,-110.85E+00,-111.41E+00,-111.01E+00,-107.14E+00,-101.63E+00,-106.86E+00,-113.41E+00,-112.45E+00,-112.87E+00,-109.92E+00,-109.47E+00,-110.76E+00,-111.02E+00,-110.79E+00,-110.90E+00,-110.44E+00,-111.29E+00,-111.66E+00,-111.65E+00,-111.99E+00,-110.31E+00,-109.48E+00,-109.99E+00,-109.03E+00,-109.43E+00,-112.52E+00,-112.74E+00,-110.05E+00,-109.96E+00,-111.26E+00,-110.07E+00,-108.35E+00,-108.03E+00,-108.62E+00,-108.93E+00,-110.04E+00,-110.63E+00,-108.97E+00,-109.52E+00,-109.93E+00,-109.07E+00,-110.47E+00,-110.15E+00,-109.51E+00,-109.88E+00,-111.45E+00,-111.08E+00,-110.05E+00,-108.40E+00,-107.90E+00,-107.98E+00,-108.41E+00,-108.80E+00,-107.97E+00,-108.13E+00,-105.69E+00,-105.41E+00,-107.14E+00,-107.55E+00,-107.59E+00,-108.95E+00,-107.66E+00,-106.58E+00,-107.51E+00,-107.87E+00,-108.05E+00,-108.28E+00,-107.43E+00,-103.73E+00,-104.87E+00,-108.80E+00,-109.63E+00,-109.19E+00,-107.45E+00,-106.30E+00,-108.33E+00,-109.64E+00,-107.23E+00,-105.24E+00,-105.98E+00,-107.58E+00,-108.11E+00,-105.72E+00,-107.18E+00,-107.39E+00,-106.12E+00,-106.56E+00,-106.57E+00,-107.46E+00,-107.89E+00,-101.80E+00,-98.131E+00,-103.25E+00,-106.78E+00,-105.15E+00,-105.65E+00,-104.95E+00,-105.98E+00,-106.18E+00,-105.23E+00,-104.75E+00,-104.96E+00,-106.23E+00,-104.89E+00,-103.18E+00,-103.84E+00,-104.51E+00,-104.72E+00,-104.55E+00,-104.15E+00,-104.34E+00,-105.91E+00,-105.80E+00,-105.81E+00,-106.58E+00,-105.46E+00,-105.36E+00,-107.13E+00,-106.43E+00,-105.21E+00,-103.18E+00,-104.68E+00,-104.09E+00,-103.15E+00,-103.52E+00,-104.77E+00,-105.27E+00,-104.57E+00,-106.57E+00,-105.73E+00,-103.94E+00,-103.86E+00,-105.37E+00,-106.78E+00,-105.14E+00,-104.27E+00,-103.82E+00,-103.50E+00,-102.93E+00,-103.25E+00,-102.94E+00,-101.97E+00,-101.20E+00,-102.33E+00,-86.112E+00,-78.464E+00,-82.695E+00,-102.94E+00,-101.08E+00,-101.29E+00,-101.94E+00,-102.10E+00,-103.44E+00,-103.79E+00,-102.02E+00,-100.46E+00,-101.97E+00,-101.64E+00,-101.65E+00,-102.59E+00,-104.01E+00,-102.96E+00,-100.87E+00,-99.808E+00,-94.297E+00,-97.857E+00,-100.60E+00,-100.93E+00,-99.731E+00,-99.352E+00,-101.33E+00,-99.154E+00,-100.71E+00,-101.31E+00,-100.55E+00,-99.044E+00,-99.173E+00,-100.96E+00,-101.70E+00,-101.88E+00,-100.98E+00,-99.381E+00,-100.23E+00,-98.728E+00,-98.283E+00,-99.482E+00,-98.931E+00,-97.604E+00,-97.033E+00,-98.629E+00,-97.598E+00,-97.517E+00,-97.660E+00,-97.055E+00,-98.171E+00,-97.074E+00,-95.881E+00,-95.925E+00,-97.040E+00,-97.001E+00,-95.073E+00,-95.477E+00,-97.019E+00,-96.412E+00,-96.281E+00,-95.607E+00,-94.939E+00,-94.884E+00,-94.213E+00,-94.969E+00,-94.804E+00,-93.098E+00,-91.821E+00,-92.732E+00,-93.937E+00,-94.473E+00,-92.633E+00,-91.920E+00,-92.441E+00,-93.309E+00,-94.117E+00,-93.342E+00,-93.339E+00,-93.119E+00,-91.444E+00,-92.298E+00,-92.390E+00,-92.722E+00,-90.858E+00,-90.748E+00,-92.138E+00,-91.025E+00,-90.351E+00,-90.396E+00,-90.207E+00,-88.489E+00,-87.149E+00,-87.580E+00,-87.746E+00,-86.475E+00,-88.402E+00,-88.001E+00,-87.422E+00,-86.521E+00,-85.929E+00,-87.379E+00,-86.303E+00,-86.350E+00,-87.019E+00,-86.005E+00,-85.302E+00,-85.497E+00,-85.235E+00,-85.413E+00,-84.514E+00,-83.493E+00,-82.117E+00,-81.058E+00,-80.565E+00,-81.417E+00,-80.761E+00,-79.610E+00,-80.442E+00,-79.713E+00,-79.426E+00,-78.967E+00,-78.216E+00,-78.439E+00,-77.916E+00,-76.039E+00,-76.890E+00,-76.360E+00,-75.439E+00,-75.375E+00,-75.663E+00,-73.942E+00,-76.403E+00,-74.714E+00,-74.500E+00,-75.693E+00,-74.125E+00,-75.585E+00,-75.734E+00,-74.613E+00,-75.788E+00,-75.235E+00,-74.697E+00,-73.803E+00,-74.265E+00,-75.525E+00,-77.456E+00,-77.907E+00,-77.874E+00,-76.660E+00,-75.375E+00,-75.483E+00,-77.962E+00,-78.301E+00,-78.284E+00,-78.341E+00,-80.178E+00,-80.236E+00,-77.414E+00,-76.403E+00,-76.691E+00,-78.602E+00,-79.959E+00,-79.086E+00,-78.510E+00,-79.477E+00,-79.551E+00,-80.277E+00,-80.381E+00,-80.625E+00,-80.301E+00,-81.117E+00,-81.798E+00,-82.612E+00,-81.681E+00,-80.947E+00,-83.178E+00,-81.773E+00,-78.343E+00,-48.225E+00,-40.859E+00,-45.586E+00,-75.024E+00,-81.229E+00,-83.710E+00,-81.013E+00,-81.258E+00,-82.199E+00,-81.741E+00,-81.383E+00,-80.876E+00,-81.457E+00,-81.014E+00,-80.130E+00,-80.118E+00,-79.544E+00,-78.928E+00,-79.376E+00,-80.793E+00,-79.296E+00,-77.357E+00,-76.801E+00,-77.378E+00,-79.432E+00,-80.348E+00,-78.281E+00,-78.129E+00,-78.586E+00,-78.397E+00,-76.001E+00,-75.189E+00,-76.397E+00,-77.881E+00,-77.944E+00,-77.652E+00,-75.318E+00,-74.172E+00,-73.933E+00,-74.589E+00,-75.183E+00,-76.371E+00,-75.093E+00,-75.737E+00,-76.140E+00,-74.397E+00,-75.193E+00,-75.158E+00,-74.065E+00,-76.682E+00,-74.054E+00,-75.213E+00,-75.283E+00,-75.333E+00,-75.841E+00,-76.978E+00,-76.023E+00,-77.435E+00,-78.519E+00,-78.184E+00,-78.757E+00,-79.289E+00,-79.621E+00,-80.466E+00,-79.774E+00,-80.170E+00,-81.562E+00,-80.785E+00,-80.650E+00,-81.141E+00,-83.114E+00,-84.366E+00,-84.679E+00,-84.386E+00,-85.271E+00,-85.533E+00,-85.560E+00,-87.020E+00,-86.184E+00,-85.961E+00,-86.955E+00,-85.054E+00,-85.772E+00,-86.720E+00,-86.663E+00,-88.049E+00,-87.578E+00,-87.648E+00,-88.687E+00,-87.736E+00,-89.007E+00,-90.270E+00,-91.271E+00,-90.394E+00,-91.278E+00,-92.369E+00,-91.363E+00,-91.496E+00,-93.334E+00,-92.472E+00,-91.664E+00,-91.102E+00,-92.623E+00,-92.720E+00,-93.629E+00,-92.035E+00,-92.682E+00,-94.071E+00,-92.710E+00,-92.481E+00,-92.894E+00,-93.385E+00,-92.554E+00,-92.559E+00,-93.071E+00,-93.951E+00,-94.285E+00,-93.411E+00,-94.927E+00,-95.270E+00,-94.822E+00,-95.744E+00,-95.436E+00,-96.641E+00,-97.475E+00,-96.024E+00,-97.305E+00,-95.962E+00,-95.761E+00,-94.763E+00,-95.742E+00,-97.969E+00,-97.112E+00,-98.279E+00,-97.415E+00,-98.048E+00,-99.219E+00,-97.786E+00,-97.814E+00,-99.872E+00,-99.295E+00,-99.015E+00,-99.786E+00,-101.24E+00,-100.31E+00,-101.22E+00,-101.41E+00,-100.84E+00,-100.88E+00,-98.793E+00,-98.222E+00,-100.42E+00,-101.20E+00,-100.81E+00,-98.704E+00,-99.477E+00,-100.14E+00,-98.876E+00,-101.21E+00,-101.08E+00,-98.334E+00,-93.981E+00,-97.354E+00,-100.43E+00,-101.63E+00,-103.56E+00,-103.15E+00,-102.77E+00,-102.62E+00,-102.63E+00,-100.73E+00,-102.15E+00,-103.60E+00,-104.09E+00,-102.69E+00,-102.13E+00,-102.10E+00,-101.04E+00,-102.89E+00,-85.137E+00,-78.366E+00,-83.484E+00,-101.90E+00,-101.55E+00,-101.42E+00,-102.02E+00,-103.49E+00,-103.81E+00,-103.57E+00,-103.00E+00,-103.37E+00,-105.05E+00,-106.38E+00,-105.45E+00,-104.41E+00,-103.11E+00,-104.55E+00,-106.31E+00,-104.09E+00,-104.39E+00,-105.56E+00,-103.59E+00,-102.79E+00,-102.66E+00,-104.83E+00,-104.40E+00,-104.63E+00,-105.14E+00,-106.38E+00,-105.38E+00,-106.24E+00,-106.40E+00,-105.19E+00,-103.99E+00,-105.31E+00,-105.19E+00,-104.88E+00,-105.74E+00,-106.74E+00,-106.19E+00,-104.41E+00,-104.36E+00,-107.08E+00,-106.45E+00,-104.69E+00,-105.31E+00,-106.47E+00,-105.45E+00,-106.23E+00,-105.69E+00,-105.98E+00,-107.07E+00,-107.16E+00,-102.64E+00,-97.461E+00,-99.779E+00,-107.98E+00,-107.60E+00,-108.25E+00,-107.13E+00,-106.69E+00,-106.22E+00,-107.12E+00,-107.28E+00,-107.49E+00,-107.64E+00,-106.26E+00,-104.94E+00,-106.18E+00,-108.70E+00,-108.76E+00,-106.64E+00,-107.27E+00,-108.66E+00,-109.12E+00,-109.99E+00,-105.50E+00,-103.24E+00,-106.46E+00,-109.55E+00,-108.23E+00,-107.56E+00,-107.21E+00,-106.81E+00,-107.22E+00,-107.31E+00,-107.28E+00,-107.96E+00,-107.15E+00,-106.03E+00,-104.86E+00,-107.23E+00,-107.41E+00,-108.27E+00,-108.70E+00,-108.17E+00,-107.85E+00,-108.08E+00,-109.46E+00,-110.50E+00,-111.39E+00,-109.95E+00,-109.76E+00,-110.59E+00,-110.24E+00,-109.44E+00,-110.26E+00,-110.30E+00,-108.34E+00,-110.43E+00,-109.96E+00,-108.94E+00,-108.93E+00,-108.31E+00,-108.37E+00,-109.65E+00,-110.25E+00,-110.02E+00,-109.95E+00,-111.76E+00,-113.03E+00,-109.38E+00,-108.94E+00,-109.71E+00,-109.58E+00,-109.94E+00,-112.44E+00,-111.30E+00,-110.57E+00,-111.03E+00,-110.82E+00,-110.39E+00,-109.68E+00,-110.07E+00,-110.78E+00,-110.51E+00,-110.09E+00,-112.21E+00,-113.50E+00,-113.78E+00,-109.11E+00,-101.83E+00,-105.30E+00,-111.13E+00,-110.63E+00,-111.16E+00,-110.73E+00,-111.12E+00,-111.13E+00,-111.29E+00,-111.13E+00,-111.83E+00,-111.38E+00,-112.56E+00,-111.82E+00,-111.18E+00,-110.27E+00,-111.02E+00,-112.58E+00,-111.55E+00,-111.96E+00,-111.30E+00,-112.29E+00,-111.27E+00,-112.35E+00,-111.85E+00,-110.33E+00,-111.03E+00,-111.15E+00,-110.91E+00,-113.31E+00,-112.58E+00,-112.64E+00,-112.53E+00,-111.89E+00,-111.68E+00,-111.29E+00,-111.91E+00,-108.36E+00,-103.65E+00,-107.97E+00,-113.18E+00,-111.76E+00,-111.54E+00,-111.87E+00,-111.54E+00,-113.54E+00,-112.13E+00,-113.74E+00,-114.47E+00,-114.27E+00,-114.96E+00,-113.55E+00,-114.33E+00,-113.93E+00,-112.91E+00,-112.20E+00,-113.27E+00,-113.53E+00,-113.61E+00,-113.38E+00,-111.17E+00,-111.92E+00,-113.04E+00,-112.85E+00,-113.89E+00,-113.56E+00,-113.37E+00,-111.28E+00,-103.94E+00,-101.02E+00,-107.63E+00,-114.29E+00,-114.34E+00,-113.91E+00,-113.54E+00,-114.11E+00,-113.46E+00,-112.58E+00,-112.17E+00,-112.87E+00'
            '''
            mean = [0, 0]
            #cov = [[1, 0], [0, 100]]  # diagonal covariance
            cov = [[1, 0], [0, 10000]]  # diagonal covariance

            x, spectrum=np.random.multivariate_normal(mean, cov, 800).T
            '''
            spectrum=gaussian_distribution.calculate_distribution(800, 4)

            print('GAUSS result len:' + str((spectrum)))
            print('GAUSS result len:'+str(len(spectrum)))


            #spectrum = spectrum.split(",")
            # print('s2', spectrum)

            if first_run:
                # self.no_val = int(self.query_instance('REQDTN').split(' ')[1])
                # self.init_results(self.no_val)
                self.fft_delay = self.no_val / self.span
                time.sleep(self.fft_delay + 5)

            if len(spectrum) != self.no_val:
                self.init_results(len(spectrum))

            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.average_linear(spectrum)
            else:
                self.average_maxhold(spectrum)

            # obw számítás, polinomiálás
            self.calculate_right_lev()
            self.calculate_obw_normalized()
            self.calculate_highest_level_smh()

            yield dict(
                time=time.time(),
                result=self.values,
                freqs=self.freqs,
                obw_data=self.obw_data,
                delay_time=self.fft_delay,

                amp_k_fact=0,
                highest=self.highest)



    def parse_trace(self, trac):
        # print('incoming trace in parse:'+str(trac))
        splitted_trac = trac.split(",")
        spectrum_array = []
        # print('0 element in parse:'+str(splitted_trac[0]))
        for raw_item in splitted_trac:
            try:
                item = float(raw_item)
                spectrum_array.append(item)
            except ValueError as e:
                self.logger.warning('float konvertalasi hiba: %s' % str(e))
        return spectrum_array

    def average_linear(self, spectrum):
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None:
                self.sums[i] += v
                self.values[i] = v
            else:
                self.sums[i] += v
                self.values[i] = self.sums[i] / self.count
        print('data req avg lin:' + str(self.values))

    def average_maxhold(self, spectrum):
        for i, v in enumerate(spectrum):
            v = float(v)
            if self.values[i] is None or v > float(self.values[i]):
                self.values[i] = v
        print('data req avg:' + str(self.values))

    def calculate_right_lev(self):
        print('curr values:' + str(self.values))
        obw = [None] * len(self.values)
        print('curr len of val:' + str(len(self.values)))
        self.trac = [None] * len(self.values)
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



    def calculate_obw_normalized(self):
        shift_value=max(self.values) #dBuV
        normalized_trac= [None] * self.no_val
        obw = [None] * self.no_val
        #self.trac = [None] * self.no_val
        act_freq = self.start_freq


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
        print('fft new max level and freq:' + str(first_max_level) + ',' + str(first_max_freq))

        for i, v in enumerate(trac_interpolation):
            if (v >= second_max_level and i != i_max):
                second_max_level = v
                second_max_freq = start_freq_max + (i * freq_step_max)
                i_max_second = i

        print('fft new max level and freq:' + str(second_max_level) + ',' + str(second_max_freq))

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

            amp_interpol_diff = amp_diff - delta_level_lookup_part
            if (abs(amp_interpol_diff) <= min_diff):
                min_diff = abs(amp_interpol_diff)
                interpolation_index = index

            delta_level_lookup_part = round(delta_level_lookup_part + 0.2, 2)
            index = index + 1  # determine the resolution of the lookup tables

        level_correction = float((delta_level_corr_lookup.split(","))[interpolation_index])
        frequency_correction = float(freq_step_max) * (
            float(((delta_freq_corr_lookup.split(","))[interpolation_index])))

        if first_max_freq <= second_max_freq:
            self.highest['seek_freq'] = first_max_freq + frequency_correction
        else:
            self.highest['seek_freq'] = first_max_freq - frequency_correction

        self.highest['seek_level'] = first_max_level + level_correction

        print('esmb seek freq' + str(self.highest['seek_freq']))
        print('esmb seek level' + str(self.highest['seek_level']))
        # print(seek_freq)

        # interpolation end

    def calculate_highest_level_smh(self):
        # TODO this interpolation method is corresponding to 200 page of SMH
        freq_step = (self.stop_freq - self.start_freq) / (len(self.trac) - 1)
        trac_interpolation = self.trac #only use the trac
        print('CURR trac:'+str(trac_interpolation))
        self.logger.warning('EK-FFT trac len:' + str(len(self.trac)))
        (max_level, max_index) = max((v, i) for i, v in enumerate(trac_interpolation))
        print('searched max level:' + str(max_level) + 'searched max index:' + str(max_index))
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
        delta_level_corr_lookup = [1.42, 1.33, 1.23, 1.14, 1.05, 0.97, 0.89, 0.81, 0.74, 0.67, 0.61, 0.55, 0.49, 0.43,
                                   0.38, 0.33, 0.29, 0.25, 0.21, 0.18, 0.14, 0.12, 0.09, 0.07, 0.05, 0.04, 0.02, 0.01,
                                   0.01, 0.00, 0.00]  # these corrections are in dB
        delta_freq_corr_lookup = [0.50, 0.48, 0.47, 0.45, 0.43, 0.41, 0.40, 0.38, 0.36, 0.35, 0.33, 0.31, 0.29, 0.28,
                                  0.26, 0.24, 0.23, 0.21, 0.19, 0.18, 0.16, 0.14, 0.13, 0.11, 0.10, 0.08, 0.06, 0.05,
                                  0.03, 0.02,
                                  0.00]  # these corrections are in relative so we need multiply by the freq_step
        if float(seek_freq) >= float((max_index * freq_step) + self.start_freq):
            # TODO on the right side
            freq_diff_right = float(seek_freq) - float((max_index * freq_step) + self.start_freq)
            self.logger.warning('ESMB-FFT right side curr freq diff:' + str(freq_diff_right))
            freq_diff_rel = float(freq_diff_right) / float(freq_step)

        if float(seek_freq) < float((max_index * freq_step) + self.start_freq):
            # TODO on the left side
            freq_diff_left = float((max_index * freq_step) + self.start_freq) - float(seek_freq)
            self.logger.warning('ESMB-FFT right side curr freq diff:' + str(freq_diff_left))

            freq_diff_rel = float(freq_diff_left) / float(freq_step)
        # TODO if rel freq diff greater than 0.5 let consider the mirrored lookup table
        if freq_diff_rel > 0.5:
            freq_diff_rel = freq_diff_rel - 0.5

        self.logger.warning('ESMB-FFT rel freq diff:' + str(freq_diff_rel))
        # TODO carry out the interpolation cycle
        print('curr len of lookup:' + str(len(delta_freq_corr_lookup)))
        for i in range(0, len(delta_freq_corr_lookup), 1):
            print('current index:' + str(delta_freq_corr_lookup[i]))
            if (float(freq_diff_rel) <= float(delta_freq_corr_lookup[i])) and (
                float(freq_diff_rel) > float(delta_freq_corr_lookup[i + 1])):
                level_corr = float(delta_level_corr_lookup[i])

        self.logger.warning('ESMB-FFT level corr:' + str(level_corr))
        seek_level = max_level + level_corr

        self.highest['seek_freq'] = seek_freq
        self.highest['seek_level'] = seek_level
        # interpolation end