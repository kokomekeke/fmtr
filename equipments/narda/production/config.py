from equipments.parameters_parser import get_parameters
import visa
import time

parameters = get_parameters(["start_f", "stop_f", "rbw_f", "vbw_f", "vbw_mode_f", "avg_f",
                              "ip_addr_f", "port_f", "avg_stat",
                             "avg_mode_f", "avg_f", "avg_time_f", "ref_level_f"])


rbw_f = str(parameters['rbw_f'])
vbw = str(parameters['vbw_f'])
vbw_mode = str(parameters['vbw_mode_f'])
reference_level = str(parameters['ref_level_f'])
start_freq_float = float(parameters['start_f'])
stop_freq_float = float(parameters['stop_f'])

span_float_hz = span_float = stop_freq_float - start_freq_float
center_freq_float_hz = center_freq_float = start_freq_float + (span_float / 2)
center_freq_float = center_freq_float / 1000000  # in MHZ
center_freq = str(center_freq_float_hz) #in HZ
span = str((span_float)) #in HZ
avg_stat = bool(parameters['avg_stat'])
avg_mode_f = str(parameters['avg_mode_f'])
avg_f = str(parameters['avg_f'])
avg_time_f = str(parameters['avg_time_f'])

ip_addr = str(parameters['ip_addr_f'])
port = str(parameters['port_f'])

rm = visa.ResourceManager('@ni')
inst = rm.open_resource('TCPIP0::' + ip_addr + '::' + port + '::SOCKET', write_termination=';',
                        read_termination=';')

config = 'SPECTRUM_CONFIG ' + center_freq + ',' + span + ',' + rbw_f + ',' + ('ON' if vbw_mode else 'OFF') + ',' + vbw + ',' + reference_level
with open('narda2.log', 'a') as f:
    f.write(config+"\n")

inst.query(config)

time.sleep(0.5) #requered by the instrument

if avg_stat:
    config='SPECTRUM_AVG_CONFIG ' + avg_mode_f + ',' + avg_f + ',' + avg_time_f
    inst.write(config)
    with open('narda2.log', 'a') as f:
        f.write(config+"\n")

inst.close()
time.sleep(0.5)