from equipments.parameters_parser import get_parameters
import visa
import time



parmeters=get_parameters(["frequency_f", # ok
                          "ip_addr_f",
                          "port_f",
                          "det_f", # ok
                          "meas_time_f", # ok
                          "bw_f", # ok
                          "dem_f", # ok
                          "divider_f" # ok
                          ])

#test : "{\"frequency_f\":12500000,\"ip_addr_f\":\"10.0.2.10\",\"port_f\":\"5555\",\"det_f\":\"RMS\",\"meas_time_f\":100,\"bw_f\":120000,\"dem_f\":\"AM\",\"divider_f\":\"LOW\"}"
frequency = float(parmeters['frequency_f'])
ip_addr=str(parmeters['ip_addr_f'])
port=(parmeters['port_f'])

meas_time = float(parmeters['meas_time_f'])
#inp_att=str(parmeters['inp_att_f'])


bw=float(parmeters['bw_f'])
dem=str(parmeters['dem_f'])
det=str(parmeters['det_f'])
#divider=str(parmeters['divider_f'])

rm = visa.ResourceManager('@ni')
inst = rm.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET', write_termination='\n', read_termination='\n')
# config the measurement
frequency = str(frequency) + " HZ"
inst.write('FREQ ' + frequency)

bw = str(bw) + " Hz"
inst.write('BAND ' + bw)

inst.write("INP:ATT:MODE AUTO")

meas_time = str(meas_time) + " ms"
inst.write("MEAS:TIME " + meas_time)

inst.write("DET " + det)
inst.write("DEM " + dem)

inst.write("*TRG")

inst.write("INP:ATT:AUTO ON")

time.sleep(0.5)

# print inst.query()