from flask import current_app
from pyvisa import constants
import visa


rm=visa.ResourceManager(current_app.config.VISA_BACKEND)
#print(rm.list_resources())

#narda=rm.open_resource('TCPIP::10.0.2.6::55555::SOCKET', read_termination=';', write_termination=';')

#narda.write('IP_CONFIG OFF,"10.0.1.7","255.255.255.0","10.0.1.254"')
#print(narda.query('IP_CONFIG?'))


baud_rate = 9600
parity_value = 'odd'
data_bits = 7

ek = rm.open_resource('ASRL/dev/ttyS1::INSTR', read_termination='\r', write_termination='\r\n')

ek.baud_rate = baud_rate
ek.data_bits = data_bits

ek.parity = constants.Parity.odd

print(ek.query('A00F?'))
'''

fft=rm.open_resource('GPIB:8:INSTR', read_termination='\n', write_termination='\n')

print(fft.query('REQDT 2 2 2'))
'''