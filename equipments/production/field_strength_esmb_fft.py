import datetime
import time
import visa
from equipments.equipment_base import *
from app.models import GlobalVar
import numpy as np
from equipments import  fft_functions as fft_func

current_kernel = app.kernel()

@kernel.service_decorator('field_strength_esmb_fft_eq', slug='field_strength_esmb_fft')
class EquipmentFieldStrengthESMBFFT(Equipment):
    count = 0
    values = []
    trac = []
    sums = []
    k_fact = 0
    mixer_fact = 0
    start_freq = 0
    stop_freq = 0
    freq_step = 0
    obw = 0
    no_val = 0
    freqs = []
    obw_data = dict()
    highest = dict()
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
        self.logger.debug('Initial number of values: %s', self.no_val)

        self.k_fact = float(parameters['k_factor'])
        self.center_freq = float(parameters['frequency_f'])
        # self.center_freq=75000
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])

        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq

        self.span = float(parameters['span_f'])
        self.obw = float(parameters['obw'])
        self.ch_selector = parameters['ch_selector_f']

        self.esmb_freq=esmb_frequency = float(parameters['receiver_frequency_f'])

        esmb_meas_time = float(parameters['meas_time_f'])
        esmb_bw = float(parameters['bw_f'])
        esmb_dem = str(parameters['dem_f'])
        esmb_det = str(parameters['det_f'])

        esmb_ip_addr = str(parameters['ip_addr_f'])

        self.mixer_fact = GlobalVar.get(key='esmb_fft_mixer').value

        self.instance = self.resource_manager.open_resource(gpib_addr,
                                                            write_termination='\n',
                                                            read_termination='\n')

        self.esmb_instance = self.resource_manager.open_resource(
            esmb_ip_addr,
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

        self.delay_non_blocking(35.0, 'CONFIG')

        # delay 1.5sec

        # print('REQER----------------')
        # self.instance.write('++addr 8')
        # self.instance.write('++auto 0')
        # buff = self.instance.write('REQER')
        # print('write1.: ', buff)
        if self.ch_selector=='A':
            self.instance.write('CHANNEL1') # refer to A
        else:
            self.instance.write('CHANNEL0') # refer to B
        time.sleep(2.5)

        self.instance.write('DEL2')  # set EOI at the instrument
        time.sleep(2.5)

        # delay 5.5 sec
        # TODO calculation sensitivity level

        self.instance.write('SENS'+str(self.ch_selector)+'0')  # manual sens
        # self.instance.write('SENSA1')  #auto sensitivity
        # self.instance.write('AUTORNGA1')   #auto range up and down

        print('kiolvasott esmb jelszint: ' + str(self.esmb_lev))

        self.instance.write('SENSADV0') #in the case of fixed
        if float(self.esmb_lev) >= 60:
            self.instance.write('SENS'+str(self.ch_selector)+'DV0')  # manual sens level
            print('sens level 0')
        elif float(self.esmb_lev) >= 40:
            self.instance.write('SENS'+str(self.ch_selector)+'DV-20')  # manual sens level
            print('sens level -20')
        elif float(self.esmb_lev) >= 20:
            self.instance.write('SENS'+str(self.ch_selector)+'DV-40')  # manual sens level
            print('sens level -40')
        elif float(self.esmb_lev) >= 0:
            self.instance.write('SENS'+str(self.ch_selector)+'DV-60')  # manual sens level
            print('sens level -60')
        else:
            self.instance.write('SENS'+str(self.ch_selector)+'DV-80')  # manual sens level
            print('sens level -80')
        time.sleep(4)

        # self.instance.write('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
        self.instance.write('CHBPWSPA') # TODO ez nem channel A specifikus?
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
        self.instance.write('CHASPCTI') # TODO ez nem channel A specifikus?
        time.sleep(0.5)

        self.instance.write(str(window))
        # self.instance.write('LAGWHANN')
        # self.instance.write('LAGWRECT')
        time.sleep(0.5)

        # self.instance.write('FRANGKHZ80')  #set up the upper frequency range to 80KHz
        # time.sleep(2.5)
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
            'receiver_frequency_f',
            'dem_f',
            'det_f',
            'divider_f',
            'bw_f'
        ], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_no = str(parameters['avg_no_f'])
        esmb_ip_addr = str(parameters['ip_addr_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')
            self.esmb_instance = self.resource_manager.open_resource(esmb_ip_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')

        fft_calculations_instance = fft_func.Fft_functions()

        att_stat = int(self.esmb_instance.query('INPut:ATTenuation:STATe?'))
        if att_stat == 1:
            self.amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
        else:
            self.amp_k_fact = 0
        #TODO temporary
        #self.instance.write('DUALT')
        #time.sleep(2)

        self.delay_non_blocking(15 + 10, "PREPARE")
        # 15 sec delay
        if parameters['avg_mode_f'] == 'SUM':
            self.instance.write('AVGSUM')
            time.sleep(2.5)
            self.instance.write('AVGNO' + avg_no)
            time.sleep(2.5)
            time.sleep(2.5)
        else:
            self.instance.write('AVGEXP')
            time.sleep(2.5)
            self.instance.write('AVGNO' + avg_no)
            time.sleep(2.5)
            self.instance.write('AVGLIMIT' + avg_no)
            time.sleep(2.5)

        self.instance.write('AVGREJEC0')
        time.sleep(2.5)
        self.instance.write('AVGOVLMX')
        time.sleep(2.5)
        self.instance.write('START')  # itt inditjuk az atlagolast
        time.sleep(2.5)

        # start = datetime.datetime.now().timestamp()
        # fft_delay = self.no_val / self.span
        # fft_delay = fft_delay+int(avg_no)
        # fft_delay = fft_delay+5 #kell meg 5sec az adat atvitelre
        try:
            self.no_val = int(self.instance.query('REQDTN').split(' ')[1]) - 1
        except Exception as ex:
            self.no_val=800
            self.logger.error('ESMB-FFT occured error in data num req;'+str(ex))
        self.logger.debug('Queried number of values: %s', self.no_val)

        self.delay_blocking((self.no_val - 1) / self.span, "MEASURE")
        self.delay_blocking(self.avg_no, "AVERAGE")
        self.delay_non_blocking(10.0, "READOUT")

        # 5sec avg disply bekapcsolas
        self.instance.write('CH'+str(self.ch_selector)+'PWSPA')
        time.sleep(5.0)

        # self.instance.write('YSCAUTO')
        # time.sleep(2.5)

        _start = datetime.datetime.now()
        # 3sec adat kiolvasas

        try:
            #trace = self.query_instance('REQDT')
            trace = self.query_instance('REQDT')  # todo only for same instrument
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

        # print('trac len before parse:' + str((trac)))

        spectrum_array =  fft_calculations_instance.parse_trace(trac)

        # print('trac len after parse:' + str(len(spectrum_array)))

        if float(min(spectrum_array)) < -800:
            self.logger.warning('occured instrument error during readout')
            # print('goto config')
            # TODO goto config, begin process again
            self.config(parameters=parameters)
        else:
            # print('spectrum_array: ', spectrum_array)

            #TODO to treat avg both in eq and numerically not required!!!
            self.spectrum_array_old=spectrum_array
            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.values = fft_calculations_instance.average_linear(self.spectrum_array_old, spectrum_array, self.count)
            else:
                self.values = fft_calculations_instance.average_maxhold(self.spectrum_array_old, spectrum_array)

            # obw számítás, polinomiálás

            self.obw_data = fft_calculations_instance.calculate_obw_normalized(spectrum_array, self.start_freq,
                                                                               self.span)

            self.highest = fft_calculations_instance.calculate_highest_level_parabolic(120 + float(self.k_fact) + float(self.amp_k_fact)+float(self.mixer_fact),float(self.esmb_freq)-float(self.center_freq), spectrum_array, self.start_freq, self.span)

            # self.freq_error = fft_calculations_instance.calc_frequency_error(float(self.esmb_freq),s

            att_stat = int(self.esmb_instance.query('INPut:ATTenuation:STATe?'))
            if att_stat == 1:
                self.amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
            else:
                self.amp_k_fact = 0

            print("values from avg : "+str(self.values))
            print('curr esmb level : ' + str(self.esmb_instance.query('SENS:DATA?')))
            print("curr esmb k_fact: " + str(self.amp_k_fact))
            print('curr ant k fact : ' + str(self.k_fact))

            yield dict(
                time=time.time(),
                result=self.values,
                freqs=self.freqs,
                obw_data=self.obw_data,
                highest=self.highest,
                amp_k_fact=self.amp_k_fact,
                delay_time=len(self.values))

