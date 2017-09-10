labels = {
    'base_measure': {
        'name': 'Name',
        'auto_export': 'Export ha kész',
    },
    'narda': {
        'start_f': 'FreqStart',
        'stop_f': 'FreqStop',
        'rbw_f': 'RBW',
        'vbw_f': 'VBW',
        'vbw_mode_f': 'VBW mode',
        'det_f': 'Detector',
        'avg_f': 'AVG number',
        'no_val_f': 'Number of values',
        'interval': 'Measurement length',
        'period': 'Sampling period',
        'antenna': 'AntennaType',
        'tracemode_f': 'Trace mode',
        'ref_level_f': 'Reference level',
        'avg_time_f': 'AVG time',
        'avg_stat': 'AVG stat',
        'avg_mode_f': 'AVG mode',
        'ip_addr_f': 'IP address',
        'port_f': 'Port number',
        'k_factor': 'K factor',
        'auto_export': 'Export ha kész',
    },
    'field_strength_ek': {
        'interval': 'Measurement length',
        'period': 'Sampling period',
        'antenna': 'AntennaType',
        'frequency_f': 'Frequency',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'meas_time_f': 'Measurement time',
        'auto_export': 'Export ha kész',
    },
    'field_strength_esmb': {
        'det_f': 'Detector',
        'interval': 'Measurement length',
        'period': 'Sampling period',
        'antenna': 'AntennaType',
'ch' : 'Channel Select',
        'frequency_f': 'Frequency',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'divider_f': 'Divider mode',
        'meas_time_f': 'Measurement time',
        'ip_addr_f': 'IP address',
        'port_f': 'Port number',
        'k_factor': 'K factor',
        'auto_export': 'Export ha kész',
    },
    'field_strength_esmb_fft': {
        'antenna': 'AntennaType',
        'frequency_f': 'Frequency',
        'avg_time_f': 'AVG time',
        'ch' : 'Channel Select',
        'avg_mode_f': 'AVG mode',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'divider_f': 'Divider mode',
        'span_f': 'FFT bandwidth',
        'window_f': 'FFT window function',
        'obw': 'Performance bandwidth',
        'k_factor': 'K factor',
        'no_val_f': 'Number of values',
        'stop_f': 'FreqStop',
        'start_f': 'FreqStart',
        'freq_fft_f': 'FFT frequency',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'field_strength_hp': {
        'center_f': 'Center frequency',
        'rbw_f': 'RBW',
        'det_f': 'Detector',
        'interval': 'Measurement length',
        'period': 'Sampling period',
        'antenna': 'AntennaType',
        'tracemode_f': 'Trace mode',
        'rbw_vbw_f': 'VBW/RBW rate',
        'ref_level_f': 'Reference level',
        'inp_att_f': 'Input damping',
        'k_factor': 'K factor',
        'stop_f': 'FreqStop',
        'start_f': 'FreqStart',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'frequency_ek_fft': {
        'antenna': 'AntennaType',
        'frequency_f': 'Frequency',
        'ch':'Channel Select',
        'avg_time_f': 'AVG time',
        'avg_mode_f': 'AVG mode',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'span_f': 'FFT bandwidth',
        'window_f': 'FFT window function',
        'obw': 'Performance bandwidth',
        'auto_export': 'Export ha kész',
    },
    'occupancy_hp': {
        'start_f': 'FreqStart',
        'stop_f': 'FreqStop',
        'rbw_f': 'RBW',
        'det_f': 'Detector',
        'no_val_f': 'Number of values',
        'interval': 'Measurement length',
        'period': 'Sampling period',
        'antenna': 'AntennaType',
        'tracemode_f': 'Trace mode',
        'rbw_vbw_f': 'VBW/RBW rate',
        'ref_level_f': 'Reference level',
        'inp_att_f': 'Input damping',
        'k_factor': 'K factor',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'schedule': {
        'type': 'Type',
        'run_date': 'Run Date',
        'start_date': 'Start Date',
        'end_date': 'End Date',
        'period_value': 'Period Value',
        'period_unit': 'Period Unit',
    },
    'additional_calculations': {
        'min': 'Min',
        'max': 'Max',
        'range': 'Range',
        'median': 'Median',
        'obw_left': 'OBW Left',
        'obw_right': 'OBW Right',
        'obw': 'OBW',
        'seek_freq': 'Seek Frequency',
        'seek_level': 'Seek Level',
        'amp_k_fact': 'AMP K FACT'
    },
    'narda_export': {
    'start_f': 'FreqStart',
    'stop_f': 'FreqStop',
    'antenna': 'AntennaType',
    'rbw_f': 'RBW',
    'no_val_f': 'Number of values',
    'period': 'Sampling period',
    'det_f': 'Detector',
}
}


class LabelMap:
    @staticmethod
    def get_labels(type):
        return labels[type] if type in labels else []

    @staticmethod
    def get_label(type, key, default=None):
        labels = LabelMap.get_labels(type)
        if key in labels:
            return labels[key]
        elif default is not None:
            return default
        else:
            return key

    @staticmethod
    def get_label_value_map(type, key_values):
        label_value_map = {}

        for key, value in key_values.items():
            label_value_map[key] = {
                'label': LabelMap.get_label(type, key),
                'value': value
            }

        return label_value_map


class TypeLabelMap(LabelMap):

    def __init__(self, type):
        if type not in labels:
            raise ValueError('The given type (%s) can not be found in the label map.' % type)

        self.type = type

    def get_labels(self):
        return super().get_labels(self.type)

    def get_label(self, key, default=None):
        return super().get_label(self.type, key, default)

    def get_label_value_map(self, key_values):
        return super().get_label_value_map(self.type, key_values)