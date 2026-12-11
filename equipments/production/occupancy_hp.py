from equipments.equipment_base import *
import time
import sys
import jsonpickle
import calendar
import visa
from flask import current_app
from equipments.production import narda_spectrum
from fmeter.exceptions import CommunicationError, OpenError

# Use the Narda spectrum analyzer instead of the legacy HP GPIB analyzer. The
# HP SCPI below is kept but not executed while this is True.
USE_NARDA = True


@kernel.service_decorator('occupancy_hp_eq')
class EquipmentOccupancyHP(Equipment):

    def config(self, parameters):
        config_timer = time.time()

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

        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])
        self.spectrum = None

        try:

            if USE_NARDA:
                # Configure the Narda spectrum analyzer instead of the HP.
                self.spectrum = narda_spectrum.NardaSpectrumAnalyzer()
                self.spectrum.configure(parameters)
                return

            # ===== Legacy HP spectrum analyzer config (kept, unused while USE_NARDA) =====
            self.instance = self.resource_manager.open_resource(gpib_addr, write_termination='\n',
                                                                read_termination='\n')
            self.instance.timeout = 20000

            #print('query instance')

            #self.write_instance('IP') #push reset
            self.write_instance('CLS')

            self.write_instance('RQS 4')

            #time.sleep(8)
            self.write_instance('ST AUTO')

            start_freq = start_freq / 1000  # start freq in kHz
            if start_freq < 1000:
                self.write_instance('FA ' + str(start_freq) + ' KHZ')
            else:
                self.write_instance('FA ' + str(start_freq / 1000) + ' MHZ')

            stop_freq = stop_freq / 1000  # stop freq in kHz
            if stop_freq < 1000:
                self.write_instance('FB ' + str(stop_freq) + ' KHZ')
            else:
                self.write_instance('FB ' + str(stop_freq / 1000) + ' MHZ')

            if resolution < 1000:
                self.write_instance('RB ' + str(resolution) + ' HZ')
            else:
                self.write_instance('RB ' + str(resolution / 1000) + ' KHZ')

            self.write_instance('VBR ' + vbw_rbw)

            '''
            if inp_att != "-1":
                self.write_instance('AT ' + inp_att)
            else:
                self.write_instance('AT AUTO')
            '''

            #time.sleep(0.5)  # kell?

            #print('hp reference level' + str(reference_level))

            #self.write_instance('RL ' + reference_level)
            #self.write_instance('DET ' + det)

            if mode == "MH":
                self.write_instance('MXMH TRA')
            else:
                self.write_instance('CLRW TRA')

            #print('amp unit'+str(self.query_instance('AUNITS DBM')))


            self.write_instance('AUNITS DBM')

            #self.write_instance('MEASOFF')

            #buff = (self.query_instance('TRA?'))

            #print('eredmeny' + str(buff))

            # time.sleep(5)  # this delay is neccesary to restart the sweeping measure method

            #self.write_instance('CONTS')

            self.write_instance('MKOFF ALL')
            # input impedance config to 50 OHm
            self.write_instance('INZ 50')

            self.write_instance('AT 10DB')

            self.write_instance('RL 0DB')
            #TODO set RL proper
            self.write_instance('MEASOFF')
            # self.write_instance('CONTS')
            self.write_instance('SNGLS')
            self.write_instance('TS')
            bef_srq = time.time()

            #self.instance.wait_for_srq()
            aft_srq = time.time()

            st_num = float(self.query_instance('ST?'))
            sweep_time = float(('%f' % st_num))
            time.sleep(1.5 * sweep_time)
            #print('Sweep time1........:' + str(sweep_time))

            self.write_instance('MKPK HI')

            mk_lev = measurement = float(self.query_instance('MKA?'))
            self.write_instance('MKOFF ALL')


            if -10<=float(mk_lev)<10:
                self.write_instance('RL 20DB')
            if -30<=float(mk_lev)<-10:
                self.write_instance('RL 0DB')
            if -50 <= float(mk_lev) < -30:
                self.write_instance('RL -20DB')
            if -70 <= float(mk_lev) < -50:
                self.write_instance('RL -40DB')
            if float(mk_lev)<-70:
                self.write_instance('RL -60DB')

            time.sleep(2)

                # auto attenuation setting
            if float(mk_lev) >= 0:
                    self.write_instance('AT 20DB')
                    attenuator = 20
            elif float(mk_lev) >= -10:
                    self.write_instance('AT 10DB')
                    attenuator = 10
            else:
                    self.write_instance('AT 0DB')
                    attenuator = 0


            fmeter.get_kernel().app.logger.warning("HP occupancy CONFIG took {} s"
                                                   .format(time.time() - config_timer))

        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="occupancy_hp", state=-1)
            self.logger.warning('HP-OCC, occured error during the communication, in config')
            raise




    def measure(self, parameters):
        meas_timer = time.time()
        self.check_parameters([
            "gpib_addr_f",
            "interval",
            "period"
        ], parameters)



        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        try:
            if not USE_NARDA and self.instance is None:
                self.instance = self.resource_manager.open_resource(gpib_addr,
                                                                    write_termination='\n', read_termination='\n')
                self.instance.timeout=20000

        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="occupancy_hp", state=-1)
            self.logger.warning('HP-OCC , occured error during the communication, in meas config')
            raise

        act = time.time()
        #print('act time:' + str(act))
        #print('actual date' + str(act))
        start_time = time.time()


        for x in range(0, (int(interval / period)+1)):
            start_time = time.time()
            try:

                if USE_NARDA:
                    # Acquire one dBm sweep from the Narda (401 points).
                    result = self.spectrum.read_trace_dbm_csv(parameters, 401)
                    sweep_time = float(self.spectrum.last_sweep_time)
                    # Narda does its own levelling; report reference/attenuator
                    # (not written back to the instrument). Numeric max here,
                    # unlike the legacy lexicographic max(trac_elem).
                    mx = max(float(v) for v in result.split(','))
                    if mx >= 10:
                        reference = 20
                    elif mx >= -10:
                        reference = 20
                    elif mx >= -30:
                        reference = 0
                    elif mx >= -50:
                        reference = -20
                    elif mx >= -70:
                        reference = -40
                    else:
                        reference = -60
                    if mx >= 0:
                        attenuator = 20
                    elif mx >= -10:
                        attenuator = 10
                    else:
                        attenuator = 0
                else:
                    # ===== Legacy HP acquisition (unused while USE_NARDA) =====
                    st_num = float(self.query_instance('ST?'))
                    sweep_time = float(('%f' % st_num))

                    #TODO waiting for srq event
                    self.write_instance('MEASOFF')
                    # self.write_instance('CONTS')
                    self.write_instance('SNGLS')
                    self.write_instance('TS')
                    bef_srq = time.time()
                    time.sleep(1.5 * int(sweep_time))
                    #self.instance.wait_for_srq()
                    aft_srq = time.time()


                    trac = self.query_instance('TRA?')


                    trac_elem = trac.split(',')
                    trac=""
                    for i_err_handle in range(0, 401):  # TODO get the no of values from sw
                        try:
                            act_elem = float(trac_elem[i_err_handle])
                            if i_err_handle == 0:
                                trac = str(act_elem)
                            else:
                                trac = trac + ',' + str(act_elem)
                        except (IndexError, ValueError):
                            act_elem = float('-100.02')
                            if i_err_handle == 1:
                                trac = str(act_elem)
                            else:
                                trac = trac + ',' + str(act_elem)
                    if -10 <= float(max(trac_elem)) < 10:
                        self.write_instance('RL 20DB')
                        reference=20
                    if -30 <= float(max(trac_elem)) < -10:
                        self.write_instance('RL 0DB')
                        reference=0
                    if -50 <= float(max(trac_elem)) < -30:
                        self.write_instance('RL -20DB')
                        reference = -20
                    if -70 <= float(max(trac_elem)) < -50:
                        self.write_instance('RL -40DB')
                        reference = -40
                    if float(max(trac_elem)) < -70:
                        self.write_instance('RL -60DB')
                        reference = -60

                    if float(max(trac_elem)) >= 0:
                        self.write_instance('AT 20DB')
                        attenuator = 20
                    elif float(max(trac_elem)) >= -10:
                        self.write_instance('AT 10DB')
                        attenuator = 10
                    else:
                        self.write_instance('AT 0DB')
                        attenuator = 0

                    result=trac

                if (x!=0):
                    yield dict(
                        time=start_time,
                        result=result.strip("\r\n\t").split(','),
                        attenuator=attenuator,
                        sweep_time=sweep_time,
                        reference=reference)
            except CommunicationError:
                #current_app.set_instrument_state(slug="occupancy_hp", state=-1)
                self.logger.warning('OCC-HP, occured error during the communication, no meas data')
                raise


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        if getattr(self, 'spectrum', None) is not None:
            self.spectrum.close()
            self.spectrum = None

        # Bertalannak kell majd a config ido csokkentesehez
        fmeter.get_kernel().app.logger.warning("HP occupancy MEAS took {} s"
                                               .format(time.time() - meas_timer))
