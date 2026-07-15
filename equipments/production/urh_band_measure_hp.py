from equipments.equipment_base import *
import time
import sys
import jsonpickle
import calendar
from equipments.production import antenna_rotator, miki_selector, adam_relay, agilent_selector
from equipments.equipment_base import *
import visa
import math
from fmeter.exceptions import CommunicationError, OpenError
import multiprocessing
import serial
import struct
'''
Mérés debug list:

1) A kitöltött formból készült configot megkapja e a measurements ben található file

2) equipment.config(parameters) korrekt e

3) az equipmentnél a measure é s aconfig megfelelően lefut e (queue_handler.py run_job fv-e)

4) konkurrencia ellenőrzése (duodem, urhhp meresek pl, de az osszes parositast ellenorizni kene
'''
@kernel.service_decorator('urh_band_measure_hp_eq')
class EquipmentURHBandMeasureHP(Equipment):
    obw_data = dict()
    agilent_module = None
    rotator_module = None
    def config(self, parameters, agilent_selector_service=None):
        self.agilent_module = None
        self.rotator_module = None
        # INFO: Végtelen ciklusba kerül, és ez okozza az antenna selector hibát
        print('hp actual parameters:' + str(parameters))

        self.check_parameters(["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f", "ref_level_f",
                               "tracemode_f", "inp_att_f", "sweep_time", "no_val_f"], parameters)

        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        self.gpib_addr=gpib_addr = str(parameters['gpib_addr_f'])
        self.center_freq=start_freq+((stop_freq-start_freq)/2)

        #print('curr gpib addr:'+str(gpib_addr))
        mode = (parameters['tracemode_f'])
        inp_att = str(parameters['inp_att_f'])
        self.rot_req = (parameters['rot_req_f'])
        #print('CURR att setting:'+str(inp_att))

        # try:
        #     self.miki_req = (parameters['miki_req_f'])
        # except Exception as ex:
        #     self.logger.info('No arguments:'+str(ex))
        #     self.miki_req=True


        try:
            self.agilent_req = (parameters['agilent_req_f'])
        except Exception as ex:
            self.logger.info('No arguments:'+str(ex))
            self.agilent_req=False


        self.average_number = (parameters['avg_number_f'])
        self.k_fact = float(parameters['k_factor'])
        self.points_num=float(parameters['no_val_f'])
        # self.miki_addr = str(parameters['gpib_addr_miki_f'])
        # self.adam_addr = str(parameters['ip_addr_adam_f'])
        self.agilent_addr = str(parameters['serial_addr_f'])
        self.yaesu_port=str(parameters['port_rotator_f'])
        self.yaesu_pos = str(parameters['act_pos_f'])
        self.ant_sel_first= str(parameters['ant_addr_first_f'])
        self.inst_sel_first = str(parameters['inst_addr_first_f'])
        self.rot_check = str(parameters['rot_req_f'])
        self.rot_pos= str(parameters['set_pos_f'])
        self.ant_addr = str(parameters.get('ant_addr_f', '112'))
        self.ant_sel = str(parameters['antenna'])
        self.span=stop_freq-start_freq

        # eddig jo

        print('setted num of points:'+str(self.points_num))


        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])
        try:

            # eddig is jó

            # adam_module=adam_relay.EquipmentAdamRELAY()
            # adam_module.config(parameters)
            print('itt beragad?')
            if self.agilent_req and agilent_selector_service is not None:
                self.agilent_module = agilent_selector_service
            print('nem')

            time.sleep(1)
            print(self.resource_manager)
            self.instance = self.resource_manager.open_resource(gpib_addr, write_termination='\n',
                                                                read_termination='\n')

            print('gpib', gpib_addr)
            self.instance.timeout = 1000000
            #self.process = multiprocessing.Process(target=eth_gpib_effort_test.prologix_ver_req())

            #self.process.start()


            '''
            ref_osc=(self.query_instance(':CAL:FREQ:REF?'))
    
            print('curr reference osc:'+str(ref_osc))
            if ref_osc=='EXT':
                self.write_instance(':CAL:FREQ:REF INT')
                print('set to internal')
            '''

            print('FIRST WRITING')
            self.write_instance('*RST')
            time.sleep(4)
            print('SECOND WRITING')

            self.write_instance(':UNIT:POW DBM')
            self.write_instance('SENS:SWE:POIN ' + str(self.points_num))


            self.write_instance('SENS:SWE:POIN '+str(self.points_num))

            self.write_instance('CONF:SAN')  # configure as an spectrum analyzer


            #print('CURR agilent start freq:'+str(start_freq))
            #print('CURR agilent stop freq:'+str(stop_freq))

            #prev_start=float(self.instance.query(':FREQ:STAR?'))
            #prev_stop=float(self.instance.query(':FREQ:STOP?'))
            #print('curr agilent resolution:'+str(resolution))

            self.write_instance(':FREQ:SPAN ' + str(int(self.span)) + ' Hz')
            time.sleep(1)

            self.write_instance(':FREQ:CENT ' + str(int(self.center_freq)) + ' Hz')
            time.sleep(3)


            self.write_instance('BAND:RES ' + str(int(resolution)) + ' Hz')


            #vbw = float(resolution) * float(vbw_rbw)

            #print('vbw set:' + str(vbw_rbw))
            if float(vbw_rbw)==-1:
                #print('set VBW/RBW to auto')
                self.write_instance('BAND:VID:RATIO:AUTO ON')
            else:
                self.write_instance('BAND:VID:RATIO:AUTO OFF')

                self.write_instance('BAND:VID:RATIO '+str(vbw_rbw))

            #self.write_instance('BAND:VID ' + str(vbw) + ' Hz')
            #print('res bw' + str(self.query_instance('BAND:RES?')))
            #print('vid bw' + str(self.query_instance('BAND:VID?')))

            # TODO attenuator set to automatically so we need ommit this parameter

            if inp_att == "-1":
                print('att set auto in hp urh')
                self.write_instance(':POW:ATT:AUTO ON')
            else:
                print('CURR att setting for particular:'+str(inp_att))
                self.write_instance(':POW:ATT:AUTO OFF')
                self.write_instance(':POW:ATT ' + str(inp_att))

            time.sleep(0.5)  # kell?


            #buff = (self.query_instance(':TRAC:DATA? TRACE1'))  # to get empty buffer in the eth-gpib controller

            #print('eredmeny' + str(buff))
            #print('data eredmeny:' + str(len(buff)))

            # TODO reference level set automatically so we need ommit this parameter

            self.write_instance(':DISPlay:WINDow:TRACe:Y:RLEVel ' + str(reference_level))

            self.write_instance(':SENS:DET ' + det)
            #print('query instance1')

            #print('det set:'+str(self.instance.query(':SENS:DET?')))


            self.write_instance('MODE ' + str(mode))

            #self.average_number=50
            #TODO allow to use srq


            self.write_instance(':INIT:CONT OFF')  # TODO we need restart the scanning
            #self.write_instance('*RST')
            #time.sleep(20)
            self.write_instance('*ESE 1')
            self.write_instance('*SRE 32')

            #self.instance.write('FORM:DATA INT,32')  # only for trace request
            self.instance.write('FORM:DATA ASCII')  # only for trace request

            #self.average=':SENS:AVER:COUN '+str(self.average_number)
            #self.write_instance(str(self.average)) #TODO set avg
            self.write_instance(':SENS:AVER:STAT OFF')
            self.write_instance(':AVER:CLE')

            if int(self.average_number)>0:
                self.write_instance(':AVER:COUN '+str(self.average_number))
            else:
                self.write_instance(':SENS:AVER:STAT OFF')

            #self.write_instance('*SRE')

            self.write_instance('SWE:TIME:AUTO ON')

            #self.write_instance(':STAT:PRES')



            time.sleep(0.1)
            #self.write_instance(':INIT:CONT OFF')
            #self.write_instance(':INIT:IMM')
            time.sleep(0.1)
            #self.write_instance('*OPC')

            #reset opc reg
            #self.write_instance('*OPC 0')
            #print('opc read by cmd:' + str(self.query_instance('*OPC?')))


            #buff = (self.query_instance(':TRAC:DATA? TRACE1'))  # to get empty buffer in the eth-gpib controller

            #print('eredmeny' + str(buff))
            #print('data eredmeny:' + str(len(buff)))
            #print('points in urh hp:'+str(self.query_instance('SENS:SWE:POIN?')))
            #print('req swe time')
            swe_time=float(self.query_instance(':SWEep:TIME?'))
            #print('begin to wait on event with swe:'+str(swe_time))
            #self.write_instance('STAT:PRES')


            #print('stb read by cmd:'+str(self.query_instance('*STB?')))
            #print('sre read by cmd:' + str(self.query_instance('*SRE?')))
            #print('sre read by cmd:' + str(self.query_instance('*ESE?')))
            #print('esr read by cmd:' + str(self.query_instance('*ESR?')))
            #print('opc read by cmd:' + str(self.query_instance('*OPC?')))
            bef_srq=time.time()
            #TODO self.instance.wait_for_srq()
            time.sleep(float(swe_time))
            #WAIT till the end of sweep
            aft_srq=time.time()
            self.write_instance(':INIT:CONT ON')

            #if aver>1 then on!!!

        #except Exception as ex:
        except (OpenError, CommunicationError): #old version
            # release miki and rotator
            fmeter.get_kernel().app.logger.warning("Exception occured in agilent config;")

            raise

    def measure_schedule(self, sch_star, sch_typ):
        #print('sch type in dev:' + str(sch_star))
        #print('sch type in dev:' + str(sch_typ))
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters, agilent_selector_service=None):
        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.no_val =int(parameters['no_val_f'])
        self.freq_step = (self.stop_freq-self.start_freq) / (self.no_val)
        self.values = [None] * self.no_val
        self.freqs = [None] * self.no_val
        self.sums = [0] * self.no_val
        self.obw = float(parameters['obw'])
        interval=1
        period=1

        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)
        #print('agilent inst is ready to measure'+str(adam_measure))
        gpib_addr = str(parameters["gpib_addr_f"])
        #interval = int(parameters["interval"])
        #period = int(parameters["period"])

        try:
            print("paramterz: ", parameters)

            if self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                    write_termination='\n', read_termination='\n')
            print("IDN TEST START")
            print(self.query_instance("*IDN?"))
            print("IDN TEST END")
            print("RESOURCE OPENED:", self.instance)
            print("CENTER BEFORE")
            print(self.query_instance(":FREQ:CENT?"))

            #CONFIGURE MIKI AND ROTATOR
            if self.rot_req==True:
                self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.setting_calibrated(parameters)

            # TODO: kéne az új selector konfigja is
            if self.agilent_req and self.agilent_module is None:
                print('agilent req:' + str(self.agilent_req))
                self.agilent_module = agilent_selector.EquipmentAgilentSELECTOR()
                self.agilent_module.config(parameters)

            # if self.miki_req==True:
            #     print('miki req:'+str(self.miki_req))
            #     self.miki_module = miki_selector.EquipmentMikiSELECTOR()
            #     self.miki_module.config(parameters)


            self.write_instance(':SENS:AVER:STAT ON')

            # print('SRQ finished in;'+str(aft_srq-bef_srq))

            self.write_instance('INITiate:REST') #CLEAR THE TRACE


            for x in range(0, int(interval / period)):
                start_time = time.time()
                #self.write_instance(':SENS:AVER:STAT OFF')
                #self.write_instance(str(self.average))  # TODO set avg

                sweep_time=st_num = float(self.instance.query(':SWE:TIME?'))
                print('curr sw:'+str(st_num))


                avg_delay=(float(self.average_number)*float(st_num))
                time.sleep(avg_delay)


                #print('res bw' + str(self.query_instance('BAND:RES?')))


                result=self.instance.agilent_binary()


                spect_array=self.parse_trace(result)
                #print('data spect res enum:' + str(len(self.values)))
                print('data spect res len:'+str(len(spect_array)))
                for i, v in enumerate(spect_array):
                    v = float(v)
                    if self.values[i] is None:
                        self.values[i] = v
                    else:
                        self.values[i] = v

                self.calculate_obw()

                #print('data res enum:' + str(self.obw_data))
                yield dict(
                    time=start_time,
                    result=result.strip("\r\n\t").split(','),
                    obw_data=self.obw_data,
                    sweep_time=sweep_time)

                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)

                if x==(interval/period)-1:
                    #when the measure finished set back the default cnfg
                    self.write_instance(':INIT:CONT ON')

                    '''
                    if self.miki_req == True:
                        #print('RELEASE miki')
                        self.miki_module = miki_selector.EquipmentMikiSELECTOR()
                        self.miki_module.release_miki()
                    if self.rot_req==True:
                        self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                        self.rotator_module.release_rotator()
                    print('hp meas end')
                    self.write_instance(':INIT:CONT ON')
                    #print('HP count:'+str(self.write_instance(':INIT:CONT?')))
                    
                    self.write_instance(':INIT:CONT OFF')
                    time.sleep(1)
                    self.write_instance(':INIT:CONT ON')  # TODO start the cnt scanning
                    self.write_instance(':FREQ:STAR 87 MHz')
                    self.write_instance(':FREQ:STAR 108 MHz')
                    
                    #self.config({'start_f': 87000000, 'stop_f': 108000000, 'rbw_f': '1000', 'det_f': 'PEAK', 'no_val_f': 401, 'interval': 20, 'period': 10, 'tracemode_f': 'WRIT', 'rbw_vbw_f': '3', 'ref_level_f': '-40', 'inp_att_f': '0', 'sweep_time': 100, 'gpib_addr_f': str(self.gpib_addr), 'k_factor': 0.0, 'ip_addr_adam_f': str(self.adam_addr), 'port_adam_f': None, 'gpib_addr_miki_f': str(self.miki_addr), 'port_rotator_f': str(self.yaesu_port),  'act_pos_f': str(self.yaesu_pos), 'ant_addr_f': str(self.ant_addr), 'ant_addr_first_f': str(self.ant_sel_first), 'antenna': str(self.ant_sel), 'auto_export': False, 'avg_number_f': 1, 'inst_addr_first_f': str(self.inst_sel_first), 'max_limit_f': 140, 'min_limit_f': 40, 'obw': '99.00', 'rot_req_f': str(self.rot_check), 'set_pos_f':str(self.rot_pos)})
    
                    if self.miki_req == True:
                        print('RELEASE miki')
                        self.miki_module.release_miki()
                    #returned_config=self.check_config() #check the demanded config, for each parameter
                    '''
        #except Exception as ex:
        except (OpenError, CommunicationError): #old version
            # release miki and rotator
            fmeter.get_kernel().app.logger.warning("Exception occured in agilent measure;")

            raise

        finally:
            if hasattr(self, 'agilent_module') and self.agilent_module is not None:
                # self.agilent_module= agilent_selector.EquipmentAgilentSELECTOR()
                self.agilent_module.release_agilent()
            self.agilent_module = None
            if self.rot_req == True and self.rotator_module is not None:
                # self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.release_rotator()
            self.rotator_module = None
            print('DEBUG agilent_module fielé:', getattr(self, 'agilent_module', 'nincs attribútum'))
            print('DEBUG agilent_req:', self.agilent_req)

    def calculate_obw(self):

        obw = [None] * self.no_val
        self.trac = [None] * self.no_val
        act_freq = self.start_freq
        #print('array content:'+str(self.trac))
        #print('curr num of val:'+str(self.no_val))
        #print('curr len of val:'+str(len(self.values)))

        for i, v in enumerate(self.values):
            
            level = int(v)
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact
            act_freq = act_freq + self.freq_step

        obw_sum = 0
        for i, v in enumerate(self.values):
            obw_value_mw = 10 ** (obw[i] / 10)  # we ignored the maximum shift, and the result will be the power in mW
            obw_sum += obw_value_mw  # the result is the sum power on the observed band

        border_value_mw = obw_sum * (((100 - self.obw) / 2) / 100)

        left_pow = 0.0
        i_left = 0
        left_freq = 0
        while left_pow < border_value_mw:
            left_value_dbm = obw[i_left]
            left_value_mw = 10 ** (
                    left_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            left_pow += left_value_mw
            left_freq = self.start_freq + (i_left * self.freq_step)
            i_left += 1

        self.obw_data['left_freq'] = left_freq

        # right frequency calculation
        right_pow = 0.0
        right_freq = 0
        i_right = self.no_val - 1
        while right_pow < border_value_mw:
            right_value_dbm = obw[i_right]
            right_value_mw = 10 ** (
                    right_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            right_pow += right_value_mw
            right_freq = self.stop_freq - ((self.no_val - 1 - i_right) * self.freq_step)
            i_right -= 1

        self.ch_power_mw = 0  # initial value in mw
        for i_ch_power in range(i_left, i_right, 1):
            curr_power_dbm = float(obw[i_ch_power])
            curr_power_mw = 10 ** (curr_power_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            self.ch_power_mw+=curr_power_mw

        #transform ch power to dBm
        self.ch_power_mw = self.ch_power_mw/len(obw)
        self.ch_power_dbm=10*math.log10(float(self.ch_power_mw))


        self.obw_data['right_freq'] = right_freq
        self.obw_data['band'] = right_freq - left_freq
        self.obw_data['calc_cf'] = ((right_freq - left_freq) / 2) + left_freq
        self.obw_data['ch_power'] = self.ch_power_dbm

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

    def check_config(self):
        print('Begin to request the configuration')
        #here we check the agilent cnfg
        power_type=0#self.instance.query(':UNIT:POW?')
        points=0#self.instance.query('SENS:SWE:POIN?')


        start_freq=self.instance.query(':FREQ:STAR?')

        stop_freq=self.instance.query(':FREQ:STOP?')

        rbw=self.instance.query('BAND:RES?')


        vbw=self.instance.query('BAND:VID?')


        att_type=0#self.instance.query(':POW:ATT:AUTO?')
        att_level=0#self.instance.query(':POW:ATT?')


        ref_lev=self.instance.query(':DISPlay:WINDow:TRACe:Y:RLEVel?')

        sel_det=0#self.instance.query(':SENS:DET?')

        count_stat=self.instance.query(':INIT:CONT?')  # TODO we need restart the scanning

        aver_stat=0#self.instance.query(':SENS:AVER:STAT?')
        aver_cle=0#self.instance.query(':AVER:CLE?')
        aver_coun=0#self.instance.query(':AVER:COUN?')

        # self.instance.query('*SRE')

        swe_mode=0#self.instance.query('SWE:TIME:AUTO?')


        swe_time = self.query_instance(':SWEep:TIME?')


        return dict(swe_time=swe_time, swe_mode=swe_mode, aver_coun=aver_coun, aver_cle=aver_cle, aver_stat=aver_stat, count_stat=count_stat,
                    sel_det=sel_det, ref_lev=ref_lev, att_level=att_level, att_type=att_type, vbw=vbw,
                    rbw=rbw, stop_freq=stop_freq, start_freq=start_freq, points=points, power_type=power_type)

