from equipments.parameters_parser import get_parameters
import visa
import time
from pyvisa.errors import *

parameters = get_parameters(
    ["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f", "ref_level_f",
     "tracemode_f", "sweeptime_f", "inp_att_f"])

# test : "{\"start_f\":10000,\"stop_f\":12000,\"gpib_addr_f\":\"18\",\"det_f\":\"SAMPLE\",\"rbw_f\":1000,\"rbw_vbw_f\":10,\"ref_level_f\":0,\"mark_stat_f\":\"ON\",\"tracemode_f\":\"MH\",\"sweeptime_f\":1,\"inp_att_f\":0}"
# if mode_f="MH" then the instrument is setting to maxhold
# if meas_restart is "ON" then the sweepeng will be restart by this command
# if marker_stat_f="ON" the the peak marker will switch on else all marker will switched off
# the GPIB address is a number what we setting on the instrument between 1-30

start_freq = float(parameters['start_f'])
stop_freq = float(parameters['stop_f'])
gpib_addr = str(parameters['gpib_addr_f'])
mode = (parameters['tracemode_f'])
no_of_values = "401"
sweeptime = float(parameters['sweeptime_f'])
inp_att = str(parameters['inp_att_f'])

resolution = float(parameters['rbw_f'])
vbw_rbw = str(parameters['rbw_vbw_f'])
reference_level = str(parameters['ref_level_f'])
det = str(parameters['det_f'])

# prefix changes
# the default is kHz

try:
    rm = visa.ResourceManager('@ni')

    inst = rm.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n', read_termination='\n')

    def inst_write(t, w, arg):
        global inst
        with open('occ_hp_eq.log', 'a') as f:
            f.write('occ hp ' + arg + ': ' + w + "\n")
        inst.write(w)
    time.sleep(0.5)

    # instrument configuration

    start_freq = start_freq / 1000  # start freq in kHz
    if start_freq < 1000:
        start_freq = 'FA ' + str(start_freq) + ' KHZ'
        inst_write(inst, start_freq, 'start')

    else:
        start_freq = start_freq / 1000  # start_freq in MHz
        start_freq = 'FA ' + str(start_freq) + ' MHZ'
        inst_write(inst, start_freq, 'start')

    time.sleep(0.5)

    stop_freq = stop_freq / 1000  # stop freq in kHz
    if stop_freq < 1000:
        stop_freq = 'FB ' + str(stop_freq) + ' KHZ'
        inst_write(inst, stop_freq, 'stop')
    else:
        stop_freq = stop_freq / 1000  # stop_freq in MHz
        stop_freq = 'FB ' + str(stop_freq) + ' MHZ'
        inst_write(inst, stop_freq, 'stop')

    time.sleep(0.1)

    if resolution < 1000:
        resolution = 'RB ' + str(resolution) + ' HZ'
        inst_write(inst, resolution, 'resolution')
    else:
        resolution = resolution / 1000  # resolutioon in KHz
        resolution = 'RB ' + str(resolution) + ' KHZ'
        inst_write(inst, resolution, 'resolution')


    vbw_rbw = 'VBR ' + vbw_rbw
    inst_write(inst, vbw_rbw, 'vbw_rbw')

    # time.sleep(0.5)

    # inst.write('AUNITS DBM')

    # time.sleep(0.5)

    if inp_att != "-1":
        inp_att = 'AT ' + inp_att
        inst_write(inst, inp_att, 'inp_att')
    else:
        inp_att = 'AT AUTO'
        inst_write(inst, inp_att, 'inp_att')

    time.sleep(0.5)

    reference_level = 'RL ' + reference_level
    inst_write(inst, reference_level, 'reference_level')

    det = 'DET ' + det
    inst_write(inst, det, 'det')

    if sweeptime < 1000:
        sweeptime = 'ST ' + str(sweeptime) + ' ms'
        inst_write(inst, sweeptime, 'sweeptime')
    else:
        sweeptime = sweeptime / 1000  # sweeptime in second
        sweeptime = 'ST ' + str(sweeptime) + ' S'
        inst_write(inst, sweeptime, 'sweeptime')

    if (mode == "MH"):
        inst_write(inst, 'MXMH TRA', 'MXMH TRA')
    else:
        inst_write(inst, 'CLRW TRA', 'CLRW TRA')

    inst_write(inst, 'MEASOFF', 'MEASOFF')

    # time.sleep(5)  # this delay is neccesary to restart the sweeping measure method

    inst_write(inst, 'CONTS', 'CONTS')

    inst_write(inst, 'MKPK HI', 'MKPK HI')  # turn on the peak marker

    # input impedance config to 50 OHm
    inst_write(inst, 'INZ 50', 'INZ 5   0')
    inst.close()

except VisaIOError as e:
    print(e.args)