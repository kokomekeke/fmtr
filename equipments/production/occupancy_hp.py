from equipments.equipment_base import *
import time
import sys


@kernel.service_decorator('occupancy_hp_eq')
class EquipmentOccupancyHP(Equipment):

    def config(self, parameters):
        self.check_parameters(["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f", "ref_level_f",
                                "tracemode_f", "sweeptime_f", "inp_att_f"], parameters)

        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        gpib_addr = str(parameters['gpib_addr_f'])
        mode = (parameters['tracemode_f'])
        sweeptime = float(parameters['sweeptime_f'])
        inp_att = str(parameters['inp_att_f'])

        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n', read_termination='\n')
        self.instance.timeout=2000000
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

        if inp_att != "-1":
            self.write_instance('AT ' + inp_att)
        else:
            self.write_instance('AT AUTO')

        time.sleep(0.5)  # kell?

        self.write_instance('RL ' + reference_level)
        self.write_instance('DET ' + det)

        if sweeptime < 1000:
            self.write_instance('ST ' + str(sweeptime) + ' ms')
        else:
            self.write_instance('ST ' + str(sweeptime / 1000) + ' S')

        if mode == "MH":
            self.write_instance('MXMH TRA')
        else:
            self.write_instance('CLRW TRA')

        self.write_instance('MEASOFF')

        # time.sleep(5)  # this delay is neccesary to restart the sweeping measure method

        self.write_instance('CONTS')
        self.write_instance('MKOFF ALL')
        # input impedance config to 50 OHm
        self.write_instance('INZ 50')

    def measure(self, parameters):
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                                write_termination='\n', read_termination='\n')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            result = self.query_instance("TRA?")

            yield dict(time=start_time, result=result)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

