from collections import OrderedDict

labels = {
    'base_measure': {
        'name': 'Mérés neve',
        'auto_export': 'Export ha kész',
    },
    'base_export_header': {
        'export_type': 'Filetype',
        'location_name': 'LocationName',
        'latitude': 'Latitude',
        'longitude': 'Longitude',
        'date': 'Date'
    },
    'narda': {
        'start_f': 'Start frekvencia',
        'stop_f': 'Stop frekvencia',
        'rbw_f': 'RBW',
        'vbw_f': 'VBW',
        'vbw_mode_f': 'VBW mód',
        'det_f': 'Detektor',
        'avg_f': 'Átlagolási szám',
        'no_val_f': 'Pontszám',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Kijelző mód',
        'ref_level_f': 'Referencia szint',
        'ref_level_normalized':'Referencia szint',
        'avg_time_f': 'Átlagolási idő',
        'avg_stat': 'AVG stat',
        'avg_mode_f': 'Átlagolási mód',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K factor',
        'sweep_time': 'Sweepelési idő',
        'auto_export': 'Export ha kész',
        'inp_att_f': 'Bemeneti csillapító',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
        'ant_k_fact':'Antenna faktor'
    },
    'field_strength_ek': {
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'Sávszélesség',
        'meas_time_f': 'Detektor időállandó',
        'auto_export': 'Export ha kész',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'field_strength_esmb': {
        'det_f': 'Detektor',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'Sávszélesség',
        'divider_f': 'Bemeneti osztó',
        'meas_time_f': 'Detektor időállandó',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K faktor',
        'auto_export': 'Export ha kész',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',

    },
    'antenna_rotator': {
        'set_pos_f': 'Pozíció',
        'act_pos_f': 'Aktuális pozíció',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        # TODO: validálni
        # 'det_f': 'Detektor',
        # 'interval': 'Mérés hossza',
        # 'period': 'Mintavételi idő',
        # 'antenna': 'Antenna típus',
        # 'frequency_f': 'Vételi frekvencia',
        # 'dem_f': 'Demodulátor mód',
        # 'bw_f': 'Sávszélesség',
        # 'divider_f': 'Bemeneti osztó',
        # 'meas_time_f': 'Detektor időállandó',
        # 'ip_addr_f': 'IP cím',
        # 'port_f': 'Port szám',
        # 'k_factor': 'K faktor',
        # 'auto_export': 'Export ha kész',
    },
    'duodem': {
        'ch1_mod_f': '1 CH moduláció',
        'wbfm_noise_dam_f': 'Aktuális pozíció',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',

        'nbfm_noise_dam_f': 'Detektor',
        'nbfm_vol_f': 'Mérés hossza',
        'ch2_meas_mod_f': 'Mintavételi idő',
        'rot_req_f':'Antenna Forgatás',
        'port_f': 'Port szám',
        # 'k_factor': 'K faktor',
        'auto_export': 'Export ha kész',
        'det_f': 'Detektor',
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'Sávszélesség',
        'divider_f': 'Bemeneti osztó',
        'meas_time_f': 'Detektor időállandó',
        'ip_addr_f': 'IP cím',
        'k_factor': 'K faktor',
        'ant_addr_first_f': 'Antenna cím',
        'inst_addr_first_f':'Műszer cím',
        'set_pos_f':'Forgatási pozíció'
    },
    'esmb_urh': {
        'det_f': 'Detektor',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'Sávszélesség',
        'divider_f': 'Bemeneti osztó',
        'meas_time_f': 'Detektor időállandó',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K faktor',
        'ant_addr_first_f': 'Antenna cím',
        'inst_addr_first_f':'Műszer cím',
        'auto_export': 'Export ha kész',
        'set_pos_f':'Forgatási pozíció',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
        'rot_req_f':'Antenna Forgatás',
    },
    'miki_selector': {
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'ant_addr_f': 'Antenna cím',
        'ant_addr_first_f': 'Alsó szint antenna',
        'ant_addr_second_f': 'Közép szint antenna',
        'ant_addr_third_f': 'Felső szint antenna',
        'inst_addr_first_f': 'Alsó szint kimenet',
        'inst_addr_second_f': 'Közép szint kimenet',
        'inst_addr_third_f': 'Felső szint kimenet',
    },
    'adam_relay': {
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'ant_addr_f': 'Antenna cím',
    },
    'sat_tandberg': {
        'fec_rate_f': 'FEC sebesség',
        'symbol_rate_f': 'Szimbólum sebesség',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'freq_set_f': 'Vevő frekvencia',
        'lnb_freq_f': 'LNB frekvencia',
        'freq_search_range_f': 'Keresési tartomány',
        'pol_select_f': 'Polarizáció választás',
        'lnb_switch_f': 'LNB kapcsoló',
        'input_no_f': 'Bemenet kapcsoló',
        'lnb_22khz_f': 'LNB 22kHz kapcsoló',
        'lnb_boost_f': 'Boost kapcsoló',
        'spectr_sense_f': 'Spect sens kapcsoló',
        'inp_roll_off_f': 'Bemeneti roll off kapcsoló',
        'inp_mod_type_f': 'Moduláció típusa',
        'outp_mode_f': 'Kimenet típusa',
        'range_mode_f': 'Tartomány választás módja',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'auto_export': 'Export ha kész',
    },
    'field_strength_esmb_fft': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'avg_no_f': 'Átlagolási idő',
        'avg_mode_f': 'Átlagolási mód',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'ESMB sávszélesség',
        'divider_f': 'ESMB bemeneti osztó',
        'span_f': 'FFT Sávszélesség',
        'window_f': 'FFT ablakozás',
        'obw': 'Elfoglalt sávszélesség',
        'esmb_fft_mixer': 'Mixer átvitel',
        'k_factor': 'K factor',
        'no_val_f': 'Pontszám',
        'stop_f': 'Stop frekvencia',
        'start_f': 'Start Frekvencia',
        'freq_fft_f': 'FFT centerfrekvencia',
        'gpib_addr_f': 'GPIB cím',
        'avg_no_f': 'Átlagolási szám',
        'auto_export': 'Export ha kész',
        'delay_time': 'Várakozási idő',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'urh_demodulation': {
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',

    },
    'field_strength_hp': {
        'center_f': 'Vételi frekvencia',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Kijelző mód',
        'rbw_vbw_f': 'VBW/RBW arány',
        'ref_level_f': 'Referencia szint',
        'inp_att_f': 'Bemeneti csillapító',
        'k_factor': 'K faktor',
        'stop_f': 'Stop frekvencia',
        'start_f': 'Start Frekvencia',
        'gpib_addr_f': 'GPIB cím',
        'auto_export': 'Export ha kész',
        'no_val_f': 'Pontszám',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'frequency_ek_fft': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'avg_no_f': 'Átlagolási idő',
        'avg_mode_f': 'Átlagolási mód',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'EK sávszélesség',
        'span_f': 'FFT Sávszélesség',
        'window_f': 'FFT ablakozás',
        'obw': 'Elfoglalt sávszélesség',
        'avg_no_f': 'Átlagolási szám',
        'auto_export': 'Export ha kész',
        'delay_time': 'Várakozási idő',
        'ek895_mixer': 'Mixer átvitel',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'fft_frequency_corr': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'avg_no_f': 'Átlagolási idő',
        'avg_mode_f': 'Átlagolási mód',
        'dem_f': 'Demoduláció mód',
        'bw_f': 'EK sávszélesség',
        'span_f': 'FFT Sávszélesség',
        'window_f': 'FFT ablakozás',
        'ek895_fft_mixer': 'Mixer átvitel',
        'obw': 'Elfoglalt sávszélesség',
        'avg_no_f': 'Átlagolási szám',
        'auto_export': 'Export ha kész',
        'delay_time': 'Várakozási idő',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'esmb_fft_frequency_corr': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'avg_no_f': 'Átlagolási idő',
        'avg_mode_f': 'Átlagolási mód',
        'dem_f': 'Demoduláció mód',
        'bw_f': 'EK sávszélesség',
        'span_f': 'FFT Sávszélesség',
        'window_f': 'FFT ablakozás',
        'esmb_fft_mixer': 'Mixer átvitel',
        'obw': 'Elfoglalt sávszélesség',
        'avg_no_f': 'Átlagolási szám',
        'auto_export': 'Export ha kész',
        'delay_time': 'Várakozási idő',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'occupancy_hp': {
        'start_f': 'Start frekvencia',
        'stop_f': 'Stop frekvencia',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'no_val_f': 'Pontszám',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Kijelző mód',
        'rbw_vbw_f': 'VBW/RBW arány',
        'ref_level_f': 'Referencia szint',
        'inp_att_f': 'Bemeneti csillapító',
        'k_factor': 'K faktor',
        'sweep_time': 'Scannelési idő',
        'gpib_addr_f': 'GPIB cím',
        'auto_export': 'Export ha kész',
        'avg_f': 'Átlagolási szám',
        'attenuator': 'Csillapító',
        'min_limit_f':'Alsó tolerancia',
        'max_limit_f':'Felső tolerancia',
    },
    'urh_band_measure_hp': {
        'start_f': 'Start frekvencia',
        'stop_f': 'Stop frekvencia',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'no_val_f': 'Pontszám',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Kijelző mód',
        'rbw_vbw_f': 'VBW/RBW arány',
        'ref_level_f': 'Referencia szint',
        'inp_att_f': 'Bemeneti csillapító',
        'k_factor': 'K faktor',
        'gpib_addr_f': 'GPIB cím',
        'auto_export': 'Export ha kész',
        'ant_addr_first_f': 'Antenna cím',
        'inst_addr_first_f':'Műszer cím',
        'set_pos_f':'Forgatási pozíció',
        'ant_addr_f':'Plisch cím',
        'rot_req_f':'Antenna Forgatás',
    },
    'urh_band_measure_hp_tandberg': {
        'start_f': 'Start frekvencia',
        'stop_f': 'Stop frekvencia',
        'rbw_f': 'RBW',
        'det_f': 'Detektor',
        'no_val_f': 'Pontszám',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'antenna': 'Antenna típus',
        'tracemode_f': 'Kijelző mód',
        'rbw_vbw_f': 'VBW/RBW arány',
        'ref_level_f': 'Referencia szint',
        'inp_att_f': 'Bemeneti csillapító',
        'k_factor': 'K faktor',
        'gpib_addr_f': 'GPIB cím',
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
    'gps_request': {
        'det_f': 'Detektor',
        'interval': 'Mérés hossza',
        'period': 'Mintavételezés',
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'dem_f': 'Demodulációs mód',
        'bw_f': 'Sávszélesség',
        'divider_f': 'Bemeneti osztó',
        'meas_time_f': 'Detektor időállandó',
        'ip_addr_f': 'IP cím',
        'port_f': 'Port szám',
        'k_factor': 'K factor',
        'auto_export': 'Export ha kész',
    },
    'additional_calculations': {
        'min': 'Min',
        'max': 'Max',
        'range': 'Range',
        'median': 'Median',
        'obw_left': 'OBW alsó frekvencia ',
        'obw_right': 'OBW felső frekvencia',
        'obw': 'Elfoglalt sávszélesség',
        'seek_freq': 'Csúcs frekvencia',
        'seek_level': 'Csúcs érték',
        'amp_k_fact': 'Bemeneti osztó',
        'freq_error': 'Frekvencia hiba',
        'delay_time': 'Várakozási idő',
        'bandw': 'Mért sávszélesség',
        'offset_frequency': 'Frekvencia eltérés',
        'alert':'Riasztási szint',

        'sweep_time': 'ScanTime',

        # Tandberg
        'signal_level': 'Bemeneti jelszint',
        'cn_ratio': 'Jel/Zaj viszony',
        'max_cn': 'Max',
        'median_cn': 'Median',
        'min_cn': 'Min',
        'range_cn': 'Range',
        'ebn_margin': 'Jel/Zaj viszony tartalék',
        'ber': 'BER',
        # Duodem
        'inputval': 'Bemeneti jelszint',
        'last_max_index': 'Csúcslöket érték',
        'max_index': 'Csúcslöket maximum',
        'fast_avg': 'Pillanatnyi modulációs teljesitmény',
        'avg_index': '60sec atlag (ITU) modulációs teljesitmény',
        'pilot_index': 'Pilot löket',
        'rds_index': 'RDS löket',
        'decoded_ps': 'RDS PS',
        'pi_bytes': 'RDS PI',

        # HP 8591
        'attenuator': 'Csillapító',

        # GPS
        'locked': 'LOCK'

    },
    'variables': {
        'esmb_freq_error': 'ESMB Frekvencia hiba',
        'ek895_freq_error': 'EK895 Frekvencia hiba',
        'esmb_mixer': 'ESMB Mixer átvitel',
        'ek895_mixer': 'EK895 Mixer átvitel',
    },
    'narda_export': {
        'start_f': 'FreqStart',
        'stop_f': 'FreqStop',
        'antenna': 'AntennaType',
        'rbw_f': 'FilterBandwidth',
        'no_val_f': 'DataPoints',
        'period': 'Sampling period',
        'det_f': 'Detector',
        'sweep_time': 'ScanTime',
        'level_units': 'LevelUnits'
    },
    'field_strength_hp_export': {
        'start_f': 'FreqStart',
        'stop_f': 'FreqStop',
        'antenna': 'AntennaType',
        'rbw_f': 'FilterBandwidth',
        'no_val_f': 'DataPoints',
        'period': 'Sampling period',
        'det_f': 'Detector',
        'sweep_time': 'ScanTime',
        'level_units': 'LevelUnits',
    },
    'hp_export': {
        'start_f': 'FreqStart',
        'stop_f': 'FreqStop',
        'antenna': 'AntennaType',
        'rbw_f': 'FilterBandwidth',
        'no_val_f': 'DataPoints',
        'period': 'Sampling period',
        'det_f': 'Detector',
        'sweep_time': 'ScanTime',
        'level_units': 'LevelUnits'
    },
    'field_strength_esmb_export': {
        'antenna': 'Antenna',
        'frequency_f': 'Vételi frekvencia',
        'det_f': 'Detektor',
        'interval': 'Mérés hossza',
        'period': 'Mintavételi idő',
        'dem_f': 'Demodulátor mód',
        'bw_f': 'Sávszélesség',
        'divider_f': 'Bemeneti osztó',
        'meas_time_f': 'Detektor időállandó',
        'PAV': 'AVG',
    },
    'fft_spectrum': {
        'antenna': 'Antenna típus',
        'frequency_f': 'Vételi frekvencia',
        'avg_no_f': 'Átlagolási idő',
        'avg_mode_f': 'Átlagolási mód',
        'dem_f': 'Demodulátor mód',
        'span_f': 'FFT Sávszélesség',
        'window_f': 'FFT ablakozás',
        'obw': 'Elfoglalt sávszélesség',
        'auto_export': 'Export ha kész',
        'delay_time': 'Várakozási idő',
        'bw_f': 'Elfoglalt sávszélesség'
    },

    'tracemode_f': {
        'MH': 'Max Hold',
        'OFF': 'OFF',
        'WRIT': 'CLEAR/WRITE',
        'MAXH': 'MAXHOLD',
        'MINH': 'MINHOLD',
        'VIEW': 'VIEW',
        'BLAN': 'BLANK',
        'ACT': 'ACT',
        'AVG': 'AVG',
        'MAX': 'MAX',
        'MAX_AVG': 'MAX_AVG',
        'MIN': 'MIN',
        'MIN_AVG': 'MIN_AVG',
        'CW': 'CLEAR/WRITE'
    },

    'gps_locked': {
        'A': 'IGEN',
        'V': 'NEM'
    },

    'det_f': {
        'PAV': 'AVG',
        'POS': 'PEAK',
        'FAST': 'FAST',
        'RMS': 'RMS'
    },

    'alert': {
        'normal': 'határon belül',
        'under': 'alatt',
        'above': 'felett'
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
        label_value_map = OrderedDict()
        if key_values is not None:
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
