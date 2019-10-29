import datetime
import time
import visa
from equipments.equipment_base import *
from fmeter.models import GlobalVar
import numpy as np
from equipments import  fft_functions as fft_func

from flask import current_app
from fmeter.exceptions import CommunicationError, OpenError
from fmeter.exceptions import MeasureException


current_kernel = fmeter.get_kernel()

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



        try:

            self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')

            self.esmb_instance = self.resource_manager.open_resource(
                esmb_ip_addr,
                write_termination='\n', read_termination='\n')

            self.esmb_instance.timeout=100000

            ref_osc = str(self.esmb_instance.query('ROSC:SOUR?'))
            ref_osc = str(ref_osc[0] + ref_osc[1] + ref_osc[2])

            # print('curr ref osc:'+str(ref_osc))
            if ref_osc == 'EXT':
                self.logger.info('ESMB ref osc works properly')

            else:
                self.esmb_instance.write('ROSC:SOUR EXT')
                self.logger.warning('ESMB receiver ref clock set to external')
                time.sleep(10)

            self.esmb_instance.write('FREQ ' + str(esmb_frequency) + ' HZ')
            self.esmb_instance.write('BAND ' + str(esmb_bw) + ' Hz')
            self.esmb_instance.write('INP:ATT:MODE LOWD')#TODO set
            self.esmb_instance.write('INP:ATT:AUTO OFF')
            self.esmb_instance.write('INP:ATT:STAT OFF')
            self.esmb_instance.write('MEAS:TIME ' + str(esmb_meas_time) + ' ms')
            self.esmb_instance.write('DET ' + esmb_det)
            self.esmb_instance.write('DEM ' + esmb_dem)
            self.esmb_instance.write('*TRG')

            #itt vissza olvassuk az attenuatort
            att_stat = int(self.esmb_instance.query('INPut:ATTenuation:STATe?'))
            print('curr esmb att status: ' + str(att_stat))
            if att_stat == 1:
                amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
            else:
                amp_k_fact = 0
            self.logger.warning('curr esmb attenuator: ' + str(amp_k_fact) +' dB')


            self.esmb_lev = float(self.esmb_instance.query('SENS:DATA?'))
            time.sleep(2*(esmb_meas_time/1000))
            print('curr esmb meas level: ' + str(self.esmb_lev) +' dBuV')
            self.esmb_lev = float(self.esmb_instance.query('SENS:DATA?'))
            #time.sleep(0.5)
            print('curr esmb meas level: ' + str(self.esmb_lev) + ' dBuV')

            # self.instance.timeout = 5000 #tmo in ms
            self.instance.timeout = 200000  # tmo in ms szerintem 2sec boven eleg...

            # self.instance.write('SRQ1')
            # time.sleep(0.5)

            self.delay_non_blocking(40, 'CONFIG')
            self.write_instance('DEL 0')  # cr+lf+eoi (1-LF) delimiter can be use
            #self.write_instance('DEL 2') #only eoi used
            time.sleep(2)
            self.instance.write('MSK 251')
            time.sleep(2)
            self.instance.write('CES')
            time.sleep(2)
            self.instance.write('CSB')
            time.sleep(2)
            self.instance.write('SRQ 1')
            time.sleep(1)
            print('REQ data num in cnfg')
            #self.no_val = str(self.instance.query('REQDT'))
            #self.write_instance('MSK 251\nCES\nCSB\nSRQ 1')

            print('CURR DT num:'+str(self.no_val))

            time.sleep(1)

            # delay 2.5sec
            self.instance.write('STOP/C') # ha esetleg menne valami a futo meres leallitasa
            time.sleep(2)
            self.instance.write('MSPECTRM')
            time.sleep(2)
            self.instance.write('POWERSCP')
            time.sleep(2)
            self.instance.write('LINFRES')
            time.sleep(2)
            self.instance.write('SINGLET')  # single display mode
            time.sleep(2)

            # delay 12.5sec
            self.instance.write('FRANGKHZ100')  #set up the upper frequency range to 100KHz
            time.sleep(2.5)
            # self.instance.write('STRFHZ0')
            # time.sleep(5)
            # self.instance.write('STPFHZ80000')
            # time.sleep(5)
            print('curr start and stop freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
            self.start_freq_m = int(1000 * self.start_freq)
            self.write_instance('STRFMHZ' + str(int(self.start_freq_m)))
            time.sleep(5)
            self.stop_freq_m = int(1000 * self.stop_freq)
            self.write_instance('STPFMHZ' + str(int(self.stop_freq_m)))
            time.sleep(5)



            # delay 1.5sec
            if self.ch_selector == 'A':
                self.instance.write('CHANNEL1')  # refer to A
            else:
                self.instance.write('CHANNEL0')  # refer to B
            time.sleep(1)

            # ide kell meg input valasztas +/- GND as AC coupling
            # ide kell meg AC coupling beallitas
            self.instance.write('PINPUT1')  # pos inp input
            time.sleep(1)
            self.instance.write('MINPUT0')  # neg imp gnd
            time.sleep(1)
            self.instance.write('COUPLE1')  # AC coupling
            time.sleep(1)
            #self.write_instance('SENS10')
            self.write_instance('SENS' + str(self.ch_selector) + '0') # manual sens
            time.sleep(1)

            # TODO calculation sensitivity level

            # print('curr esmb lev: ' + str(self.esmb_lev) +' dBuV')
            sens_level = int(float(self.esmb_lev)-120+20+20)  # dbuV to dBV conversion and add 20dB margin and 10dB gain of esmb preamp (ATT:MODE LOWN/NORM)
            # sens_level=0

            if sens_level <= -60:
                sens_level = -60  # limit the lower sens level to -60
            print('curr sens level: ' + str(sens_level) + ' dBV')

            self.instance.write('SENS' + str(self.ch_selector) + 'DV' + str(sens_level))
            # print('SENS' + str(self.ch_selector) + 'DV' + str(sens_level))
            time.sleep(0.5)
            '''
            self.write_instance('SENSA1')
            time.sleep(2)
            self.write_instance('SENSADV10')
            time.sleep(2)

            '''
            if float(self.esmb_lev) >= 60:
                self.instance.write('SENS'+str(self.ch_selector)+'DV0')  # manual sens level
                print('sens level 30')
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
            time.sleep(0.5)


            #self.instance.write('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
            # time.sleep(0.5)
            # self.instance.write('STOP/C')  #ezt itt nem tudom micsoda, nem talaltam ilyen parancsot a gepkonyvben
            # self.instance.write('CH' + str(self.ch_selector) + 'SPCTI')
            # time.sleep(0.5)

            # self.instance.write(str(window))
            # self.instance.write('LAGWHANN')
            # self.instance.write('LAGWRECT')
            # time.sleep(0.5)


            #self.instance.write('YSCAUTO')
            time.sleep(2.5)

            self.instance.write('YSCUPDB' + str(sens_level))
            time.sleep(0.5)
            self.instance.write('YSCLOWDB' + str(sens_level - 100))
            time.sleep(0.5)
            '''
            self.write_instance('YSCUPDB80')
            time.sleep(0.5)
            self.write_instance('YSCLOWDB-20')
            time.sleep(0.5)
                '''
            # end of frequency req and set

            # self.instance.write('START')
            # self.instance.write('STRFHZ ' + str(self.start_freq))
            # self.instance.write('STPFHZ ' + str(self.stop_freq))

            # SRQ settings is required to get the status information from the instrument

            # self.instance.write('START') #ezt nem egesezen ertem miert kell itt az atlagolas elinditani...
            # time.sleep(0.5)
        except (CommunicationError, OpenError):
            raise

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

        try:
            if self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                    write_termination='\n',
                                                                    read_termination='\n')
                self.esmb_instance = self.resource_manager.open_resource(esmb_ip_addr,
                                                                    write_termination='\n',
                                                                    read_termination='\n')

            self.instance.timeout=100000
            self.esmb_instance.timeout=100000

            fft_calculations_instance = fft_func.Fft_functions()



            att_stat = int(self.esmb_instance.query('INPut:ATTenuation:STATe?'))
            if att_stat == 1:
                self.amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
            else:
                self.amp_k_fact = 0

            self.logger.warning('curr esmb-fft amp_k_fact: ' + str(self.amp_k_fact) +' dB')



            self.write_instance('DEL 0') #cr+lf+eoi (1-LF) delimiter can be use
            time.sleep(2)
            self.delay_non_blocking(30, "PREPARE")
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
            self.instance.write('START')  # itt inditjuk az atlagolast
            time.sleep(2.5)

            start = datetime.datetime.now().timestamp()
            # fft_delay = self.no_val / self.span
            # fft_delay = fft_delay+int(avg_no)
            # fft_delay = fft_delay+5 #kell meg 5sec az adat atvitelre
            try:
                self.no_val = int(self.instance.query('REQDTN').strip('REQDTN\r'))
            except Exception as ex:
                self.no_val=800
                self.logger.error('ESMB-FFT-FS occured error in data num req;'+str(ex))
            print('queried number of values: ' + str(self.no_val))
            # self.logger.debug('queried number of values: ', str(self.no_val))

            fft_delay = float(self.no_val / self.span) + 1
            self.delay_blocking(int(40+(fft_delay*2)), "MEASURE")
            self.delay_blocking(self.avg_no, "AVERAGE")
            self.delay_non_blocking(10.0, "READOUT")

            # 5sec avg display bekapcsolas
            self.instance.write('CH'+str(self.ch_selector)+'PWSPA')
            time.sleep(5.0)

            # self.instance.write('YSCAUTO')
            # time.sleep(2.5)

            _start = datetime.datetime.now()
            # 3sec adat kiolvasas

            i_read=0

            while(i_read<30):
                trace = self.query_instance('REQDT')  # todo only for same instrument
                print('trac read from inst:'+str(trace))

                #trac = trace.split(' ')[1]
                print('trace split.......: ', trace)

                # TODO excite spectrum contain any not excaptable data replace it, if the length is not enough index err and extend it
                trac_elem = trace.split(',')
                print('trac len..........: ' + str(len(trac_elem)))
                #print('trac elements max.....: ' + str(max(trac_elem)+120))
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
                        self.logger.info('ESMB-FFT-FREQ final invalid spectrum')
                        print('not valid spectr fft'+str(spectrum_array))
                        if i_read>28:
                            print('Raise meas exc in fft')
                            raise MeasureException
                        else:
                            self.delay_non_blocking(30.0, "READOUT")
                            i_read += 1
                            print('step in fft')
                            time.sleep(30)
                else:
                    #print('Break in fft')
                    break


            self.spectrum_array_old=spectrum_array
            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                self.values = fft_calculations_instance.average_linear(self.spectrum_array_old, spectrum_array, self.count)
            else:
                self.values = fft_calculations_instance.average_maxhold(self.spectrum_array_old, spectrum_array)


                # obw számítás, polinomiálás

            self.obw_data = fft_calculations_instance.calculate_obw_normalized(spectrum_array, self.start_freq, self.span)

            #self.highest = fft_calculations_instance.calculate_highest_level_parabolic(120 + float(self.k_fact) + float(self.amp_k_fact)+float(self.mixer_fact),float(self.esmb_freq)-float(self.center_freq),spectrum_array,self.start_freq, self.span)

            self.highest = fft_calculations_instance.calculate_highest_level_parabolic(120 + float(self.k_fact)+float(self.amp_k_fact)+float(self.mixer_fact), 0, spectrum_array, self.start_freq,       self.span)
            # self.freq_error = fft_calculations_instance.calc_frequency_error(float(self.esmb_freq),s
            #self.highest['seek_freq']=round(self.highest['seek_freq'], 3)

            # print("curr esmb level:" + str(self.esmb_measure))
            # print('curr esmb kfact:' + str(self.k_fact))

            yield dict(
                    time=time.time(),
                    result=self.values,
                    freqs=self.freqs,
                    obw_data=self.obw_data,
                    highest=self.highest,
                    amp_k_fact=self.amp_k_fact,
                    delay_time=len(self.values))
        except (CommunicationError, OpenError):
            #current_app.set_instrument_state(slug="field_strength_esmb_fft", state=-1)
            self.logger.warning('ESMB-FFT, occured error during the communication, no data result')
            raise

