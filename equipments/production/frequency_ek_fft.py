import datetime
from equipments.equipment_base import *
from pyvisa import constants
import time
import visa
from equipments import  fft_functions as fft_func
from fmeter.common import AddressPeel as peel

from flask import current_app
from fmeter.exceptions import CommunicationError, OpenError
from fmeter.exceptions import MeasureException
from equipments.production import field_strength_ek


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
        peel_proc = peel(str(parameters['port_ek_f']))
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

            #ek_visa_resource_address = self.resolve_serial_address_platform_independent(address_part=self.ek_port)
            # print('ek ports:' + str(ek_visa_resource_address))
            #self.ek_instance = self.resource_manager.open_resource(ek_visa_resource_address, read_termination='\r', write_termination='\r\n')



            self.ek_module = field_strength_ek.EquipmentFieldStrengthEK()
            self.ek_module.config(parameters)  # todo parameters should be modify
            measurement = self.ek_module.compensation_level  # level from ek instrument


            # self.write_instance('SRQ1')
            # time.sleep(0.5)
            self.delay_non_blocking(20.0, 'CONFIG')
            # delay 5.5 sec



            self.delay_non_blocking(40, 'CONFIG')
            self.write_instance('DEL 0')  # cr+lf+eoi (1-LF) delimiter can be use
            # self.write_instance('DEL 2') #only eoi used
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
            # self.no_val = str(self.instance.query('REQDT'))
            # self.write_instance('MSK 251\nCES\nCSB\nSRQ 1')

            print('CURR DT num:' + str(self.no_val))

            time.sleep(1)

            # delay 2.5sec
            self.instance.write('STOP/C')  # ha esetleg menne valami a futo meres leallitasa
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
            self.instance.write('FRANGKHZ100')  # set up the upper frequency range to 100KHz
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
            self.instance.write('SENS' + str(self.ch_selector) + 'DV-10')
            #self.instance.write('SENS'+str(self.ch_selector)+'DV'+str(sens_level))
            time.sleep(0.5)



            self.instance.write('YSCUPDB' + str(-10))
            time.sleep(1)
            self.instance.write('YSCLOWDB' + str(-110))
            time.sleep(1)

            self.instance.write(str(window))
            # self.instance.write('LAGWHANN')
            # self.instance.write('LAGWRECT')
            time.sleep(3)

            #self.instance.write('FRANGKHZ20')  # set up the upper frequency range to 80KHz
            #time.sleep(2.5)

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
        peel_proc = peel(str(parameters['port_ek_f']))
        self.ek_port = peel_proc.addr_peel()



        fft_calculations_instance = fft_func.Fft_functions()
        try:
            if self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                write_termination='\n',
                                                                read_termination='\n')

            self.write_instance('DEL 0')  #eoi can be use

            #self.write_instance('DEL 2')  # cr+lf+eoi (1-LF) delimiter can be use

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
            #start 2x
            self.instance.write('START')
            time.sleep(2.5)
            self.instance.write('START')
            time.sleep(2.5)

            try:
                self.no_val = int(self.instance.query('REQDTN').strip('REQDTN\r'))
            except Exception as ex:
                self.logger.error('EK-FFT-FS occured error in data num req;' + str(ex))
                self.no_val=800

            # print('fft_no_val', self.no_val)

            self.delay_blocking(int((self.no_val/ self.span)*1.5), "MEASURE")
            self.delay_blocking(self.avg_no, "AVERAGE")
            self.delay_non_blocking(10.0, "READOUT")

            # 5sec avg disply bekapcsolas
            self.instance.write('CH'+str(self.ch_selector)+'PWSPA')
            time.sleep(5.0)

            #self.instance.write('YSCAUTO')
            #time.sleep(2.5)

            _start = datetime.datetime.now()
            # 3sec adat kiolvasas
            i_read=0
            while(i_read<30):
                trac = self.query_instance('REQDT').strip('\r')  # todo only for same instrument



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
                self.compensation_level=self.ek_module.compensation_level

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

                if float(min(spectrum_array)) < -800:
                    self.logger.warning('occured instrument error during readout')
                    self.logger.info('ESMB-FFT-FREQ final invalid spectrum')
                    if i_read > 28:
                        raise MeasureException
                    else:
                        self.delay_non_blocking(30.0, "READOUT")
                        i_read += 1
                        time.sleep(30)
                else:
                    #spectr is valid
                    break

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



