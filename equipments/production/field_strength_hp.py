from equipments.equipment_base import *
import time
import visa
from datetime import timedelta
import datetime
from flask import current_app
from fmeter.exceptions import CommunicationError, OpenError

@kernel.service_decorator('field_strength_hp_eq')
class EquipmentFieldStrengthHP(Equipment):

    def config(self, parameters):
        self.check_parameters([
            "start_f",
            "stop_f",
            "gpib_addr_f",
            "det_f",
            "rbw_f",
            "rbw_vbw_f",
            "ref_level_f",
            "tracemode_f",
            "inp_att_f"
        ], parameters)



        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        gpib_addr = str(parameters['gpib_addr_f'])
        mode = (parameters['tracemode_f'])
        inp_att = str(parameters['inp_att_f'])
        # self.sweep_time = str(parameters['self.sweep_time_f'])
        self.sweep_time = int(parameters["period"])

        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        self.reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])

        try:
            self.instance = self.resource_manager.open_resource(gpib_addr, write_termination='\n',
                                                                read_termination='\n')
            self.instance.timeout = 20000

            #self.write_instance('IP')  # push reset

            #time.sleep(8)

            #print('BEGIN to request trac')

            self.write_instance('CLS')

            self.write_instance('RQS 4')

            self.write_instance('AUNITS DBM')

            self.write_instance('CLRW TRA') #clear tra before measure

            #trac = str(self.query_instance('TRA?'))

            #print('TRA in hp:'+str(trac))


            #self.write_instance('ST 10 s')
            self.write_instance('ST '+str(self.sweep_time)+' s')

            start_freq = start_freq / 1000  # start freq in kHz
            if start_freq < 1000:
                self.write_instance('FA ' + str(start_freq) + ' KHZ')
                time.sleep(1)
                self.write_instance('FA ' + str(start_freq) + ' KHZ')
            else:
                self.write_instance('FA ' + str(start_freq / 1000) + ' MHZ')
                time.sleep(1)
                self.write_instance('FA ' + str(start_freq / 1000) + ' MHZ')
            time.sleep(1)

            stop_freq = stop_freq / 1000  # stop freq in kHz
            if stop_freq < 1000:
                self.write_instance('FB ' + str(stop_freq) + ' KHZ')
                time.sleep(1)
                self.write_instance('FB ' + str(stop_freq) + ' KHZ')
            else:
                self.write_instance('FB ' + str(stop_freq / 1000) + ' MHZ')
                time.sleep(1)
                self.write_instance('FB ' + str(stop_freq / 1000) + ' MHZ')

            time.sleep(1)

            if resolution < 1000:
                self.write_instance('RB ' + str(resolution) + ' HZ')
            else:
                self.write_instance('RB ' + str(resolution / 1000) + ' KHZ')

            time.sleep(1)

            #TODO we should set the ST or not?
            #self.write_instance('ST ' + str(self.sweep_time))

            # TODO vbw ratio not need
            self.write_instance('VBR ' + vbw_rbw)
            '''
            if inp_att != "-1":
                self.write_instance('AT ' + inp_att)
            else:
                self.write_instance('AT AUTO')
            '''
            #self.write_instance('RL ' + self.reference_level)

            self.write_instance('AT 10DB')
            time.sleep(2)
            self.write_instance('RL 10DB')
            time.sleep(2)

            #self.write_instance('DET ' + det) TODO

            if mode == "MH":
                self.write_instance('MXMH TRA')
            else:
                self.write_instance('CLRW TRA')

            time.sleep(1)

            self.write_instance('INZ 50')

            time.sleep(1)

            self.write_instance('MEASOFF')
            '''
            time.sleep(0.5)
            #self.write_instance('CONTS')
            self.write_instance('SNGLS')
            time.sleep(1)
            self.write_instance('TS')
            bef_srq=time.time()
            time.sleep(2 * self.sweep_time)
            #self.instance.wait_for_srq()
            aft_srq=time.time()
            print('waiting time for srq:'+str(aft_srq-bef_srq))
            '''
            #self.write_instance('MKPK HI')
            # input impedance config to 50 OHm

            self.sweep_time = self.query_instance("ST?")


            print('st from cnfg:' + str(self.sweep_time))
            #time.sleep(2*float(self.sweep_time)) #before first cycle required to waiting for one clear trace
            '''
            self.write_instance('MKPK HI')
            time.sleep(1)

            mk_lev = measurement = float(self.query_instance('MKA?'))
            self.write_instance('MKOFF ALL')

            if -10<=float(mk_lev)<10:
                self.rl_val=20
                #self.write_instance('RL 20DB')
            if -30<float(mk_lev)<-10:
                self.rl_val = 0
                #self.write_instance('RL 0DB')
            if -50 <= float(mk_lev) < -30:
                self.rl_val = -20
                #self.write_instance('RL -20DB')
            if -70 <= float(mk_lev) < -50:
                self.rl_val = -40
                #self.write_instance('RL -40DB')
            if float(mk_lev)<-70:
                self.rl_val = -60
                #self.write_instance('RL -60DB')

            self.write_instance('RL '+str(self.rl_val)+'DB')
            time.sleep(2)
            self.write_instance('RL ' + str(self.rl_val) + 'DB')
            time.sleep(2)

                #self.write_instance('RL ' + str(int(mk_lev) + 30))  # set the required self.reference level
            self.instance.timeout = 20000
            self.reference = float(self.query_instance("RL?"))
            print('self.reference level.....:' + str(self.reference))

            # auto attenuation setting
            if float(mk_lev) >= 0:
                self.write_instance('AT 20DB')
                self.attenuator = 20
            elif float(mk_lev) >= -10:
                self.write_instance('AT 10DB')
                self.attenuator = 10
            else:
                self.write_instance('AT 0DB')
                self.attenuator = 0

            time.sleep(2)
            '''
            self.write_instance('AT 10DB')
            time.sleep(2)
        
        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="field_strength_hp", state=-1)
            self.logger.warning('HP-FS, occured error during the communication, in config')
            raise


    def measure(self, parameters):
        self.check_parameters([
            "gpib_addr_f",
            "interval",
            "period"
        ], parameters)



        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        try:

            if self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                    write_termination='\n', read_termination='\n')
                self.instance.timeout=20000
        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="field_strength_hp", state=-1)
            self.logger.warning('HP-FS , occured error during the communication, in meas config')
            raise


        start_time = time.time()
        index=1

        for x in range(-1, (int(interval / period))):

            cyc_begin_time=time.time()
            try:
                self.write_instance('MEASOFF')
                # self.write_instance('CONTS')
                time.sleep(0.5)
                self.write_instance('SNGLS')
                time.sleep(0.5)
                self.write_instance('TS')
                time.sleep(0.5)
                self.write_instance('TS')
                bef_srq = time.time()
                time.sleep(1.5*period)
                #self.instance.wait_for_srq()
                aft_srq = time.time()
                print('waiting time for srq in meas:' + str(aft_srq - bef_srq))
                

                #time.sleep(float(self.sweep_time))

                print('BEGIN to request TRA?:')
                trac=str(self.query_instance('TRA?'))
                print('tra from hp:'+str(trac))


                trac_elem = trac.split(',')
                trac = ""
                for i_err_handle in range(0, 401):  # TODO get the no of values from sw
                    try:
                        act_elem = float(trac_elem[i_err_handle])
                        if i_err_handle == 0:
                            trac = str(act_elem)
                        else:
                            trac = trac + ',' + str(act_elem)
                    except (IndexError, ValueError):
                        print('occured a value or index error')
                        self.logger.warning('occured a value or index error')
                        act_elem = float('-100.02')
                        if i_err_handle == 1:
                            trac = str(act_elem)
                        else:
                            trac = trac + ',' + str(act_elem)

                result=trac

                measurement=max(result.split(','))
                print('max res:'+str(measurement))
                '''
                if -10 <= float(measurement) < 10:
                    self.reference=self.rl_val = 20
                    # self.write_instance('RL 20DB')
                if -30 < float(measurement) < -10:
                    self.reference=self.rl_val = 0
                    # self.write_instance('RL 0DB')
                if -50 <= float(measurement) < -30:
                    self.reference=self.rl_val = -20
                    # self.write_instance('RL -20DB')
                if -70 <= float(measurement) < -50:
                    self.reference=self.rl_val = -40
                    # self.write_instance('RL -40DB')
                if float(measurement) < -70:
                    self.reference=self.rl_val = -60
                    # self.write_instance('RL -60DB')
                print('set hp to rl:'+str(self.reference))
                '''
                #print('set reference to:' +str(int(float(measurement)+10)))
                self.write_instance('RL ' + str(int(float(measurement)+10)) + 'DB')
                time.sleep(2)
                self.write_instance('RL ' + str(int(float(measurement)+10)) + 'DB')
                self.reference=str(int(float(measurement)+10))
                time.sleep(2)
                #single_time_domain_result = trac

                if float(measurement) >= 0:
                    #self.write_instance('AT 20DB')
                    self.attenuator = 20
                elif float(measurement) >= -10:
                    #self.write_instance('AT 10DB')
                    self.attenuator = 10
                else:
                    #self.write_instance('AT 0DB')
                    self.attenuator = 0

                print('set att:'+str(self.attenuator))
                self.write_instance('AT ' + str(self.attenuator) + 'DB')
                time.sleep(2)
                self.write_instance('AT ' + str(self.attenuator) + 'DB')
                time.sleep(2)



                act_time=time.time()
                end_time=start_time+period*index

                start_date=datetime.datetime.fromtimestamp(start_time).strftime('%Y-%m-%d %H:%M:%S')

                end_date = datetime.datetime.fromtimestamp(end_time).strftime('%Y-%m-%d %H:%M:%S')

                print('curr hp meas data hp' + str(measurement))

                if x!=-1:

                    yield dict(
                            start_time=start_time,
                            end_time=end_time,
                            time=act_time,
                            result=measurement,
                            time_domain_result=result.strip("\r\n\t").split(','),
                            attenuator=self.attenuator,
                            sweep_time=float(self.sweep_time),
                            reference=self.reference
                    )
            except (OpenError, CommunicationError):
                #current_app.set_instrument_state(slug="field_strength_hp", state=-1)
                self.logger.warning('HP-FS, occured error during the communication, no meas data')
                act_time=time.time()
                raise

            index=index+1
            sl = period - (act_time - cyc_begin_time)
            if sl > 0:
                time.sleep(sl)
