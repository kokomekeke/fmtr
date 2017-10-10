labels = {
    'base_measure': {
        'name': 'Name',
        'auto_export': 'Export ha kész',
    },
    'narda': {
        'start_f': 'Kezdeti Frekvencia',
        'stop_f': 'Végfrekvencia',
        'rbw_f': 'RBW',
        'vbw_f': 'VBW',
        'vbw_mode_f': 'VBW mode',
        'det_f': 'Detektor',
        'avg_f': 'AVG number',
        'no_val_f': 'Adatpontok',
        'interval': 'mérés hossza',
        'period': 'mérési időtartam',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Trace mód',
        'ref_level_f': 'Referencia típus',
        'avg_time_f': 'AVG time',
        'avg_stat': 'AVG stat',
        'avg_mode_f': 'AVG mód',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K factor',
        'auto_export': 'Export ha kész',
    },
    'field_strength_ek': {
        'interval': 'mérés hossza',
        'period': 'mérési időtartam',
        'antenna': 'Antenna típus',
        'frequency_f': 'Frekvencia',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'meas_time_f': 'Mérési Időtartam',
        'auto_export': 'Export ha kész',
    },
    'field_strength_esmb': {
        'det_f': 'Detektor',
        'interval': 'mérés hossza',
        'period': 'mérési időtartam',
        'antenna': 'Antenna típus',
        'frequency_f': 'Frekvencia',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'divider_f': 'Divider mode',
        'meas_time_f': 'Mérési Időtartam',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K factor',
        'auto_export': 'Export ha kész',
    },
    'field_strength_esmb_fft': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Frekvencia',
        'avg_time_f': 'AVG time',
        'avg_mode_f': 'AVG mód',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'divider_f': 'Divider mode',
        'span_f': 'FFT bandwidth',
        'window_f': 'FFT window function',
        'obw': 'Performance bandwidth',
        'k_factor': 'K factor',
        'no_val_f': 'Adatpontok',
        'stop_f': 'Végfrekvencia',
        'start_f': 'Kezdeti Frekvencia',
        'freq_fft_f': 'FFT frequency',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'field_strength_hp': {
        'center_f': 'Center frequency',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'interval': 'mérés hossza',
        'period': 'mérési időtartam',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Trace mód',
        'rbw_vbw_f': 'VBW/RBW rate',
        'ref_level_f': 'Referencia típus',
        'inp_att_f': 'Bemeneti csillapítás',
        'k_factor': 'K factor',
        'stop_f': 'Végfrekvencia',
        'start_f': 'Kezdeti Frekvencia',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'frequency_ek_fft': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Frekvencia',
        'avg_time_f': 'AVG time',
        'avg_mode_f': 'AVG mód',
        'dem_f': 'Demodulation mode',
        'bw_f': 'KF bandwidth',
        'span_f': 'FFT bandwidth',
        'window_f': 'FFT window function',
        'obw': 'Performance bandwidth',
        'auto_export': 'Export ha kész',
    },
    'occupancy_hp': {
        'start_f': 'Kezdeti Frekvencia',
        'stop_f': 'Végfrekvencia',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'no_val_f': 'Adatpontok',
        'interval': 'mérés hossza',
        'period': 'mérési időtartam',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Trace mód',
        'rbw_vbw_f': 'VBW/RBW rate',
        'ref_level_f': 'Referencia típus',
        'inp_att_f': 'Bemeneti csillapítás',
        'k_factor': 'K factor',
        'gpib_addr_f': 'GPIB address',
        'auto_export': 'Export ha kész',
    },
    'schedule': {
        'type': 'típus',
        'run_date': 'Futási Időpont',
        'start_date': 'Kezdeti Itőpont',
        'end_date': 'Vég Időpont',
        'period_value': 'Periódus érték',
        'period_unit': 'Periódus mérték',
    },
    'additional_calculations': {
        'min': 'Min',
        'max': 'Max',
        'range': 'Range',
        'median': 'Median',
        'obw_left': 'OBW Left',
        'obw_right': 'OBW Right',
        'obw': 'OBW',
        'seek_freq': 'Seek Frekvencia',
        'seek_level': 'Seek Level',
        'amp_k_fact': 'AMP K FACT'
    },
    'narda_export': {
    'start_f': 'Kezdeti Frekvencia',
    'stop_f': 'Végfrekvencia',
    'antenna': 'Antenna típus',
    'rbw_f': 'RBW',
    'no_val_f': 'Adatpontok',
    'period': 'mérési időtartam',
    'det_f': 'Detektor',
}
}


class LabelMap:
    @staticmethod
    def get_labels(type):
        print("getting labels")
        return labels[type] if type in labels else []

    @staticmethod
    def get_label(type, key, default=None):
        print("getting a singla label for type: ",type)
        labels = LabelMap.get_labels(type)
        if key in labels:
            return labels[key]
        elif default is not None:
            return default
        else:
            return key

    @staticmethod
    def get_label_value_map(type, key_values):
        print("getting label value maps")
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