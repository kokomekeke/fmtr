import datetime
from equipments.equipment_base import *
from pyvisa import constants
import time
import visa
from equipments import  fft_functions as fft_func
from app.common import AddressPeel as peel

from flask import current_app
from app.exceptions import CommunicationError, OpenError
from app.exceptions import MeasureException


@kernel.service_decorator('frequency_ek_fft_eq', slug='frequency_ek_fft')
class EquipmentFrequencyEKFFT(Equipment):
    count = 0
    values = []
    trac = []
    sums = []
    k_fact = 0
    start_freq = 0
    stop_freq = 0
    freq_step = 0
    mixer_fact=0
    obw = 0
    no_val = 0
    freqs = []
    obw_data = dict()
    amp_k_fact=0
    highest = dict()
    ek_frequency=0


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
        #self.no_val = int(parameters['no_val_f'])
        self.center_freq = float(parameters['frequency_f'])
        print('center:' + str(self.center_freq))
        # self.center_freq=12000
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.ek_freq = float(parameters['receiver_frequency_f'])
        self.ek_meas_time = float(parameters['meas_time_f'])
        self.ek_dem = str(parameters['dem_f'])
        self.ek_bw = float(parameters['bw_f'])
        self.ch_selector = parameters['ch_selector_f']
        peel_proc = peel(str(parameters['port_f']))
        self.ek_port = peel_proc.addr_peel()
        baud_rate = 2400
        parity_value = 'odd'
        data_bits = 7
        self.obw_data = dict()
        self.obw_data['start_freq'] = self.start_freq
        self.obw_data['stop_freq'] = self.stop_freq
        self.span = float(parameters['span_f'])
        self.obw = float(parameters['obw'])
        #self.init_results(self.no_val)

        try:
            serial_args = str(parameters['serial_args']).split('::')
        except:
            serial_args = str(parameters['serial_args'])
        print('serial args:' + str(serial_args))

        serial_parameters = ['BAUDRATE', 'PARITY', 'BITS', 'STOP', 'FLWCNT']
        ordered_args = [None] * len(serial_parameters)
        for i_req in range(0, len(serial_parameters), 1):
            i_given = 0
            while i_given < len(serial_args):
                # for i_given in range(0, len(serial_args), 1):
                if str(serial_parameters[i_req]) == str(serial_args[i_given].split(':')[0]):
                    ordered_args[i_req] = str(serial_args[i_given]).split(':')[1]
                    break
                i_given += 1

        # communication config

        print('ordered args:' + str(ordered_args))

        try:
            self.baud_rate = int(ordered_args[0])
        except:
            self.baud_rate = 9600
        try:
            self.parity_value = ordered_args[1]
        except:
            self.parity_value = "None"
        try:
            self.data_bits = int(ordered_args[2])
        except:
            self.data_bits = 8

        #TODO delet asap
        self.baud_rate = 2400
        self.parity_value = 'odd'
        self.data_bits = 7

        try:

            self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')

            self.instance.timeout=10000

            ek_visa_resource_address = self.resolve_serial_address_platform_independent(address_part=self.ek_port)
            # print('ek ports:' + str(ek_visa_resource_address))
            self.ek_instance = self.resource_manager.open_resource(ek_visa_resource_address, read_termination='\r',
                                                                   write_termination='\r\n')

            self.ek_instance.timeout=10000

            self.ek_instance.baud_rate = self.baud_rate
            self.ek_instance.data_bits = self.data_bits


            # parity setting
            # it can be "even" "odd" "none"
            if self.parity_value == "ODD":
                self.instance.parity = constants.Parity.odd

            if self.parity_value == "None":
                self.instance.parity = constants.Parity.none

            if self.parity_value == "EVEN":
                self.instance.parity = constants.Parity.even
            # print('config freq:' + str(self.start_freq) + ',' + str(self.stop_freq))

            # self.instance.timeout = 5000 #tmo in ms
            self.ek_instance.timeout = 10000  # tmo in ms szerintem 2sec boven eleg...
            #before fft measure we should set the EK 895 ###############################################################
            self.ek_instance.write('A00R0')
            # print('erre atall'+str(self.instance.query('A00R?')))
            # print('ek frei:' + str(self.ek_freq))
            self.ek_instance.write('A00F' + str(int(self.ek_freq)))
            # self.ek_instance.write('A00R0')
            self.ek_instance.write('A00DWC' + str(self.ek_meas_time))
            # ezt a szunetet miert irjuk ki? nem okoz ez valami ismeretlen parancs valaszt?
            # self.ek_instance.write(" ")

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

            # print('EK895REC: start the measurement')
            # start the measurement
            self.ek_instance.write('A00STC')
            self.ek_instance.write('ACO')

            i = 0
            while (i <= 100):
                try:
                    raw_level = str((self.ek_instance.query('A00L?')))
                    print('raw level:' + str(raw_level))
                    raw_level.split()
                    self.compensation_level = raw_level.strip('\nL')
                    print('curr comp lev :' + str(self.compensation_level))
                    if raw_level == '\nP0' or raw_level == '\nP1':
                        self.logger.info('EK seral req fail')
                    elif i == 100:
                        self.compensation_level = 0
                        self.logger.info('EK seral req achieved lev')
                        break
                    else:
                        break
                except UnicodeDecodeError:
                    self.logger.info('EK serial problem')
                i += 1
                time.sleep(0.01)

            measurement = int(self.compensation_level) #itt volt egy [:1] utana amirol nem tudom h mi, de olyan mintha csak az elso karaktert szedte volna ki a stringbol...

            # measurement=10
            print('curr measurement: ' + str(measurement))

            self.ek_instance.write('A00IF1,1,12000')  # set IF Frequ to 12KHz

            self.ek_instance.write('A00R2')  # set to DGC

            self.ek_instance.write('A00D' + str(int(measurement)-6)) # DGC szint beallitasa szint -6dB re
            # self.ek_instance.write('A00D120')
            time.sleep(0.5)
            # print('ek erosites erre all be: '+str(self.ek_instance.query('A00R?')))

            #END of EK 895 config ######################################################################################
            # self.instance.write('SRQ1')
            # time.sleep(0.5)


            # self.instance.timeout = 5000 #tmo in ms
            self.instance.timeout = 10000  # tmo in ms szerintem 2sec boven eleg...

            # self.write_instance('SRQ1')
            # time.sleep(0.5)
            self.delay_non_blocking(20.0, 'CONFIG')
            # delay 5.5 sec


            #self.instance.write('DUALT')
            time.sleep(1)
            if self.ch_selector=='A':
                self.instance.write('CHANNEL1') #refer to A
            else:
                self.instance.write('CHANNEL0')  # refer to B
            time.sleep(0.5)
            self.write_instance('SENS' + str(self.ch_selector) + '0') # manual sens
            time.sleep(0.5)
            self.instance.write('PINPUT1')  # pos inp input
            self.instance.write('MINPUT0')  # neg imp gnd
            self.instance.write('COUPLE1')  # AC coupling


            # 5sec avg disply bekapcsolas
            self.instance.write('CH'+str(self.ch_selector)+'PWSPA')
            time.sleep(5.0)

            # self.write_instance('DEL0') #cr+lf+eoi (1-LF) delimiter can be use

            self.instance.write('SENS'+str(self.ch_selector)+'0')  # manual sens
            # self.instance.write('SENS'+str(self.ch_selector)+'1')  # auto sensitivity
            time.sleep(2)

            # TODO sensitivity setting avoding overload

            print('mert jelszint  : ' + str(measurement))
            sens_level=measurement-120+6 # dbuV to dBV conversion and add 6dB margin
            sens_level=10 #mivel az EK kimenet 0dBm re all be az agc vel ide kell allitani
            if sens_level <= -60:
                sens_level = -60 # limit the lower sens level to -60
            print('curr sens level: ' + str(sens_level))

            self.instance.write('SENS'+str(self.ch_selector)+'DV'+str(sens_level))
            time.sleep(0.5)


            """
            if float(measurement) >= 60:
                self.instance.write('SENS'+str(self.ch_selector)+'DV-40')  # manual sens level
                print ('sens level -40')
            elif float(measurement) >= 40:
                self.instance.write('SENS'+str(self.ch_selector)+'DV-60')  # manual sens level
                print ('sens level -60')
            else:
                self.instance.write('SENS'+str(self.ch_selector)+'DV-80')  # manual sens level
                print ('sens level -80')
            time.sleep(0.5)
            """

            self.instance.write('YSCUPDB' + str(sens_level))
            time.sleep(0.5)
            self.instance.write('YSCLOWDB' + str(sens_level - 100))
            time.sleep(0.5)

            # self.instance.write('UNITVAL00') #szerintem igy vonatkoik a chA ra 0=chA
            # time.sleep(0.5)
            # self.instance.write('STOP/C')  #ezt itt nem tudom micsoda, nem talaltam ilyen parancsot a gepkonyvben
            self.instance.write('STOP')
            time.sleep(2)
            self.instance.write('MSPECTRM')
            time.sleep(0.5)
            self.instance.write('POWERSCP')
            time.sleep(0.5)
            self.instance.write('LINFRES')
            time.sleep(0.5)
            self.instance.write('SINGLET')  # single display mode
            time.sleep(0.5)
            #self.instance.write('SEL1')  # slect display 1 bar single display mode ban ez nem igazan...
            #time.sleep(0.5)
            self.instance.write('CH'+str(self.ch_selector)+'SPCTI')
            time.sleep(2)

            self.instance.write(str(window))
            # self.instance.write('LAGWHANN')
            # self.instance.write('LAGWRECT')
            time.sleep(3)

            #self.instance.write('FRANGKHZ20')  # set up the upper frequency range to 80KHz
            #time.sleep(2.5)

            print('act start and stop freq:' + str(self.start_freq) + ',' + str(self.stop_freq))
            self.instance.write('STRFHZ0')
            time.sleep(5)
            self.instance.write('STPFHZ20000')
            time.sleep(5)

            self.start_freq_m = int(1000 * self.start_freq)
            self.write_instance('STRFMHZ' + str(int(self.start_freq_m)))
            time.sleep(5)
            self.stop_freq_m = int(1000 * self.stop_freq)
            self.write_instance('STPFMHZ' + str(int(self.stop_freq_m)))
            time.sleep(5)

        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="frequency_ek_fft", state=-1)
            self.logger.warning('EK-FFT, occured error during the communication, in config')
            raise

    def measure(self, parameters):
        #self.esmb_measure = esmb_measure #TODO ide majd az EK meres kell
        self.check_parameters(['gpib_addr_f', 'frequency_f', 'avg_no_f', 'avg_mode_f',
                               'window_f', 'no_val_f', 'start_f', 'stop_f', 'span_f',  'obw'], parameters)

        gpib_addr = str(parameters['gpib_addr_f'])
        avg_no = str(parameters['avg_no_f'])
        peel_proc = peel(str(parameters['port_f']))
        self.ek_port = peel_proc.addr_peel()

        self.baud_rate = 2400
        self.parity_value = 'odd'
        self.data_bits = 7

        fft_calculations_instance = fft_func.Fft_functions()
        try:
            if self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')

                ek_visa_resource_address = self.resolve_serial_address_platform_independent(address_part=self.ek_port)
                self.ek_instance = self.resource_manager.open_resource(ek_visa_resource_address, read_termination='\r',
                                                                       write_termination='\r\n')

                self.ek_instance.baud_rate = self.baud_rate
                self.ek_instance.data_bits = self.data_bits
                self.ek_instance.timeout = 10000

                # parity setting
                # it can be "even" "odd" "none"
                if self.parity_value == "ODD":
                    self.instance.parity = constants.Parity.odd

                if self.parity_value == "None":
                    self.instance.parity = constants.Parity.none

                if self.parity_value == "EVEN":
                    self.instance.parity = constants.Parity.even

            self.instance.timeout=10000
            self.ek_instance.timeout=10000

            #self.write_instance('DEL0')  # cr+lf+eoi (1-LF) delimiter can be use

            self.delay_non_blocking(10 + 15, "PREPARE")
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
            self.instance.write('START')
            time.sleep(2.5)

            try:
                self.no_val = int(self.instance.query('REQDTN').split(' '))
            except Exception as ex:
                self.logger.error('EK-FFT-FS occured error in data num req;' + str(ex))
                self.no_val=800

            # print('fft_no_val', self.no_val)

            self.delay_blocking((self.no_val) / self.span, "MEASURE")
            self.delay_blocking(self.avg_no, "AVERAGE")
            self.delay_non_blocking(10.0, "READOUT")

            # 5sec avg disply bekapcsolas
            self.instance.write('CH'+str(self.ch_selector)+'PWSPA')
            time.sleep(5.0)

            #self.instance.write('YSCAUTO')
            #time.sleep(2.5)

            _start = datetime.datetime.now()
            # 3sec adat kiolvasas


            trac = self.query_instance('REQDT')  # todo only for same instrument



            print('ek_fft trac:'+str(trac))
            trac = trac.split(' ')[1]
            print('trac..........: ', trac)
            # TODO excite spectrum contain any not excaptable data replace it, if the length is not enough index err and extend it
            trac_elem = trac.split(',')
            print('trac len:' + str(len(trac_elem)))
            print('trac elements:' + str(trac_elem))
            self.no_val = len(trac_elem)
            trac = ""

            #self.normalization_level = format(str((self.ek_instance.query('A00L?')).split('\nL')[1]))
            i = 0
            while (i <= 100):
                try:
                    raw_level = str((self.ek_instance.query('A00L?')))
                    print('raw level:'+str(raw_level))
                    raw_level.split()
                    self.compensation_level=raw_level.strip('\nL')
                    print('curr comp lev:'+str(self.compensation_level))
                    if raw_level == '\nP0' or raw_level == '\nP1':

                        self.logger.info('EK seral req fail')
                    elif i == 100:
                        self.compensation_level = 0
                        self.logger.info('EK seral req achieved lev')
                        break
                    else:
                        break
                except UnicodeDecodeError:
                    self.logger.info('EK serial problem')
                i += 1
                time.sleep(0.01)


            self.normalization_level=self.compensation_level
            self.logger.info('EK-FFT-FS occured normaization lev;' + str(self.normalization_level))

            #self.logger.error('EK-FFT occured ek freq;' +self.ek_instance.query('A00F?'))

            for i_err_handle in range(0, len(trac_elem)):  # TODO get the no of values from sw
                try:
                    act_elem = (float(trac_elem[i_err_handle]))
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

            spectrum_array = fft_calculations_instance.parse_trace(trac)

            if float(spectrum_array[1]) < -800:
                # ha nagyon nem jo a spektrum loggoljuk az esemenyt
                self.logger.info('EK-FFT-FREQ invalid spectrum')
                raise MeasureException

            self.spectrum_array_old = spectrum_array
            self.count += 1
            if parameters['avg_mode_f'] == 'LINEAR':
                    self.values = fft_calculations_instance.average_linear(self.spectrum_array_old, spectrum_array,                                                                   self.count)
            else:
                    self.values = fft_calculations_instance.average_maxhold(self.spectrum_array_old, spectrum_array)

                # obw számítás, polinomiálás
            max_in_trac=max(self.values)
                #print('curr max in values bef:' + str(max(self.values)))

            self.values=fft_calculations_instance.trace_normalization(-float(max_in_trac)+float(self.normalization_level)-float(120), self.values)

            self.obw_data = fft_calculations_instance.calculate_obw_normalized(spectrum_array, self.start_freq,
                                                                                   self.span)
            self.highest = fft_calculations_instance.calculate_highest_level_parabolic(
                    120 + float(self.k_fact), 0, self.values, self.start_freq,
                    self.span)

            # self.freq_error = fft_calculations_instance.calc_frequency_error(float(self.ek_freq), self.highest['seek_freq'])

            yield dict(
                    time=time.time(),
                    result=self.values,
                    freqs=self.freqs,
                    obw_data=self.obw_data,
                    highest=self.highest)
        except CommunicationError:
            #current_app.set_instrument_state(slug="frequency_ek_fft", state=-1)
            self.logger.warning('EK-FFT, occured error during the communication, no data result')
            raise



