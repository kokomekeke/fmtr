
from visa import constants
import visa



port = 'ASRL/dev/ttyS0'  # TODO don't work in pyvisa sim backend
#        port='ASRL4'

rm=visa.ResourceManager('@py')
inst=rm.open_resource(port + '::INSTR', read_termination='\r\n',write_termination='\r\n')

inst.baud_rate = 9600
inst.data_bits = 8

inst.timeout = 20000

inst.parity = constants.Parity.none


#inst.write('F')

'''
inst.write("S")
inst.write("O")
inst.write("Y")
'''

act_pos = inst.query('C')
act_pos=act_pos.split('=')[1]
print('actual position:' + str(float(act_pos)*1.208))

