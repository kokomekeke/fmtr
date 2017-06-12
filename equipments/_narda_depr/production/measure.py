from equipments.equipment_base import get_parameters
import visa
import time
import sys
import os

parameters = get_parameters(["ip_addr_f", "port_f", "tracemode_f", "det_f", "no_val_f", "interval", "period"])

no_of_values = str(parameters['no_val_f'])
detector = str(parameters['det_f'])
tracemode = str(parameters['tracemode_f'])
interval = int(parameters['interval'])
period = float(parameters['period'])

ip_addr = str(parameters['ip_addr_f'])
port = str(parameters['port_f'])

rm = visa.ResourceManager('@ni')
inst = rm.open_resource('TCPIP0::' + ip_addr + '::' + port + '::SOCKET', write_termination=';',
                        read_termination=';')

for x in range(0, int(interval/period)):
    start_time = time.time()

    inst.query('DEV_ID?')
    det = 'SPECTRUM_DETECTOR? 1,' + tracemode + ',1,' + detector + ',' + no_of_values
    # with open('narda2.log', 'a') as f:
    #     f.write(det + "\n")

    # ez az eredeti

    trac = inst.query(det)
    measurement = trac.split("\r")
    # with open('narda.log', 'a') as f:
    #     f.write(str(measurement) + "\n")

    if len(measurement) < 4:
        sys.exit(1)

    print(str(start_time) + ": " + measurement[3].rstrip(','))

    end_time = time.time()
    sl = period - (end_time - start_time)
    if sl > 0:
        time.sleep(sl)

