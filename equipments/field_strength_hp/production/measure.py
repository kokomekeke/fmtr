from equipments.parameters_parser import get_parameters
import visa
import time

parameters = get_parameters(["gpib_addr_f", "interval", "period"])
# test python hp8591_measurement.py "{\"gpib_addr_f\":18,\"interval\":20,\"period\":5}"
with open('occupancy_hp.log', 'a') as f:
    f.write(str(parameters) + "\n")
gpib_addr = str(parameters["gpib_addr_f"])
interval = int(parameters["interval"])
period = int(parameters["period"])

rm = visa.ResourceManager('@ni')
inst = rm.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n', read_termination='\n')

for x in range(0, int(interval/period)):
    start_time = time.time()
    inst.write('MKPK HI')
    measurement = inst.query("MKA?")
    inst.write('MKOFF ALL')

    print(str(start_time) + ": " + measurement)

    end_time = time.time()
    sl = period - (end_time - start_time)
    if sl > 0:
        time.sleep(sl)

