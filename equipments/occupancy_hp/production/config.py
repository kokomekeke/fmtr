from equipments.parameters_parser import get_parameters
import visa
import time

parameters = get_parameters(
    ["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "vbw_f", "rbw_vbw_f", "ref_level_f", "mark_stat_f",
     "tracemode_f", "sweeptime_f", "inp_att_f"])

# test : "{\"start_f\":10000,\"stop_f\":12000,\"gpib_addr_f\":\"18\",\"det_f\":\"SAMPLE\",\"rbw_f\":1000,\"vbw_f\":300,\"rbw_vbw_f\":10,\"ref_level_f\":0,\"mark_stat_f\":\"ON\",\"tracemode_f\":\"MH\",\"sweeptime_f\":1,\"inp_att_f\":0}"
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
vbw = float(parameters['vbw_f'])
vbw_rbw = str(parameters['rbw_vbw_f'])
reference_level = str(parameters['ref_level_f'])
det = str(parameters['det_f'])
mark_stat = str(parameters['mark_stat_f'])

# prefix changes
# the default is kHz

stop_freq = stop_freq / 1000  # stop freq in kHz

rm = visa.ResourceManager('@ni')
with open('occupancy_hp_res.log', 'a') as f:
    f.write(str(rm.list_resources()) + "\n")

inst = rm.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n', read_termination='\n')
# inst = rm.open_resource('TCPIP0::10.0.2.6::55555::SOCKET', write_termination=';', read_termination=';')

# instrument configuration

start_freq = start_freq / 1000  # start freq in kHz
if start_freq < 1000:
    start_freq = 'FA ' + str(start_freq) + ' KHZ'
    inst.write(start_freq)
else:
    start_freq = start_freq / 1000  # start_freq in MHz
    start_freq = 'FA ' + str(start_freq) + ' MHZ'
    inst.write(start_freq)

stop_freq = stop_freq / 1000  # stop freq in kHz
if stop_freq < 1000:
    stop_freq = 'FB ' + str(stop_freq) + ' KHZ'
    inst.write(stop_freq)
else:
    stop_freq = stop_freq / 1000  # stop_freq in MHz
    stop_freq = 'FA ' + str(stop_freq) + ' MHZ'
    inst.write(stop_freq)

if resolution < 1000:
    resolution = 'RB ' + str(resolution) + ' HZ'
    inst.write(resolution)
else:
    resolution = resolution / 1000  # resolutioon in KHz
    resolution = 'RB ' + str(resolution) + ' KHZ'
    inst.write(resolution)

if vbw < 1000:
    vbw = 'RB ' + str(vbw) + ' HZ'
    inst.write(vbw)
else:
    vbw = vbw / 1000  # vbw in KHz
    vbw = 'RB ' + str(vbw) + ' KHZ'
    inst.write(vbw)

vbw_rbw = 'VBR ' + vbw_rbw
inst.write(vbw_rbw)

# time.sleep(0.5)

# inst.write('AUNITS DBM')

# time.sleep(0.5)

if inp_att != "-1":
    inp_att = 'AT ' + inp_att
    inst.write(inp_att)
else:
    inp_att = 'AT AUTO'
    inst.write(inp_att)

reference_level = 'RL ' + reference_level
inst.write(reference_level)

det = 'DET ' + det
inst.write(det)

if sweeptime < 1000:
    sweeptime = 'ST ' + str(sweeptime) + ' ms'
    inst.write(sweeptime)
else:
    sweeptime = sweeptime / 1000  # sweeptime in second
    sweeptime = 'ST ' + str(sweeptime) + ' S'
    inst.write(sweeptime)

if (mode == "MH"):
    inst.write('MXMH TRA')
    inst.write('MXMH TRA')
else:
    inst.write('CLRW TRA')
    inst.write('CLRW TRA')

inst.write('MEASOFF')

time.sleep(5)  # this delay is neccesary to restart the sweeping measure method

inst.write('CONTS')

if mark_stat == "ON":
    inst.write('MKPK HI')  # turn on the peak marker
    inst.write('MKPK HI')  # turn on the peak marker
else:
    inst.write('MKOFF ALL')  # turn off all the peak marker
    inst.write('MKOFF ALL')  # turn off all the peak marker

# input impedance config to 50 OHm
inst.write('INZ 50')
