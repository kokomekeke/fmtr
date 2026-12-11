import time
import datetime
from equipments.equipment_base import *
from equipments.production import narda_spectrum
from fmeter.exceptions import CommunicationError, OpenError

# Use the Narda spectrum analyzer instead of the legacy HP GPIB analyzer. The
# HP SCPI below is kept but not executed while this is True.
USE_NARDA = True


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
        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        self.reference_level = str(parameters['ref_level_f'])
        self.sweep_time = int(parameters["period"])

        inp_att = str(parameters['inp_att_f'])
        det = str(parameters['det_f'])
        self.spectrum = None

        try:
            if USE_NARDA:
                # Configure the Narda spectrum analyzer instead of the HP.
                self.spectrum = narda_spectrum.NardaSpectrumAnalyzer()
                self.spectrum.configure(parameters)
                return

            # ===== Legacy HP spectrum analyzer config (kept, unused while USE_NARDA) =====
            self.instance = self.resource_manager.open_resource(
                gpib_addr,
                write_termination='\n',
                read_termination='\n'
            )
            self.instance.timeout = 20000  # in ms

            self.write_instance('CLS')
            self.write_instance('RQS 4')
            self.write_instance('AUNITS DBM')
            self.write_instance('CLRW TRA')  # clear tra before measure

            self.write_instance(f"ST {str(self.sweep_time)} s")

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

            # TODO we should set the ST or not?
            # self.write_instance('ST ' + str(self.sweep_time))

            # TODO vbw ratio not need
            self.write_instance('VBR ' + vbw_rbw)

            self.write_instance('AT 10DB')
            time.sleep(2)
            self.write_instance('RL 10DB')
            time.sleep(2)

            if mode == "MH":
                self.write_instance('MXMH TRA')
            else:
                self.write_instance('CLRW TRA')

            time.sleep(1)

            self.write_instance('INZ 50')

            time.sleep(1)

            self.write_instance('MEASOFF')

            self.sweep_time = self.query_instance("ST?")

            self.write_instance('AT 10DB')
            time.sleep(2)

        except (OpenError, CommunicationError):
            # current_app.set_instrument_state(slug="field_strength_hp", state=-1)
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

            if not USE_NARDA and self.instance is None:

                self.instance = self.resource_manager.open_resource(
                    gpib_addr,
                    write_termination='\n',
                    read_termination='\n'
                )
                self.instance.timeout = 20000

        except (OpenError, CommunicationError):
            self.logger.warning('HP-FS , occured error during the communication, in meas config')
            raise

        start_time = time.time()
        index = 1

        for x in range(-1, (int(interval / period))):

            cyc_begin_time = time.time()
            try:

                if USE_NARDA:
                    # Acquire one dBm sweep from the Narda (401 points).
                    result = self.spectrum.read_trace_dbm_csv(parameters, 401)
                    sweep_time = float(self.spectrum.last_sweep_time)
                    # Keep the legacy reference/attenuator reporting shape. The
                    # Narda does its own levelling, so these are reported, not
                    # written back to the instrument.
                    measurement = max(result.split(','))
                    self.reference = str(int(float(measurement) + 10))
                    if float(measurement) >= 0:
                        self.attenuator = 20
                    elif float(measurement) >= -10:
                        self.attenuator = 10
                    else:
                        self.attenuator = 0
                else:
                    # ===== Legacy HP acquisition (unused while USE_NARDA) =====
                    self.write_instance('MEASOFF')
                    time.sleep(0.5)

                    self.write_instance('SNGLS')
                    time.sleep(0.5)

                    self.write_instance('TS')
                    time.sleep(0.5)

                    self.write_instance('TS')
                    time.sleep(1.5 * period)

                    trac = str(self.query_instance('TRA?'))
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
                            self.logger.warning('occured a value or index error')
                            act_elem = float('-100.02')

                            if i_err_handle == 1:
                                trac = str(act_elem)
                            else:
                                trac = trac + ',' + str(act_elem)

                    result = trac

                    measurement = max(result.split(','))

                    self.write_instance(f"RL { str(int(float(measurement) + 10)) }DB")
                    time.sleep(2)
                    self.write_instance(f"RL { str(int(float(measurement) + 10)) }DB")
                    self.reference = str(int(float(measurement) + 10))
                    time.sleep(2)

                    # Setting the Attenuator
                    if float(measurement) >= 0:
                        self.attenuator = 20
                    elif float(measurement) >= -10:
                        self.attenuator = 10
                    else:
                        self.attenuator = 0

                    self.write_instance(f"AT {str(self.attenuator)}DB")
                    time.sleep(2)
                    self.write_instance(f"AT {str(self.attenuator)}DB")
                    time.sleep(2)

                    sweep_time = float(self.sweep_time)

                act_time = time.time()
                end_time = start_time + period * index

                if x != -1:  # First iteration only for setup, we do not need to save it.
                    yield {
                        'start_time':           start_time,
                        'end_time':             end_time,
                        'time':                 act_time,
                        'result':               measurement,
                        'time_domain_result':   result.strip("\r\n\t").split(','),
                        'attenuator':           self.attenuator,
                        'sweep_time':           sweep_time,
                        'reference':            self.reference
                    }

            except (OpenError, CommunicationError):
                self.logger.warning('HP-FS, occured error during the communication, no meas data')
                raise

            index = index + 1
            seconds_to_sleep = period - (act_time - cyc_begin_time)

            if seconds_to_sleep > 0:
                time.sleep(seconds_to_sleep)

        if getattr(self, 'spectrum', None) is not None:
            self.spectrum.close()
            self.spectrum = None
