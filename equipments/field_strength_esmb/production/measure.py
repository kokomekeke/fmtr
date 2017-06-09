from equipments.parameters_parser import get_parameters
import visa
import time

parmeters=get_parameters(["ip_addr_f",
                          "port_f",
                          "interval", # ok
                          "period" # ok
                          ])

#test it: "{\"ip_addr_f\":\"10.0.2.10\",\"port_f\":\"5555\",\"interval\":20,\"period\":5}"

ip_addr=str(parmeters['ip_addr_f'])
port=(parmeters['port_f'])

interval=int(parmeters["interval"])
period=int(parmeters["period"])

rm = visa.ResourceManager('@ni')
inst = rm.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET', write_termination='\n', read_termination='\n')

for x in range(0, int(interval/period)):
    start_time = time.time()

    measurement =inst.query('SENS:DATA?')

    print(str(start_time) + ": " + measurement)

    end_time = time.time()
    sl = period - (end_time - start_time)
    if sl > 0:
        time.sleep(sl)
