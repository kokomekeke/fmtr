print('IMPORT ETH_GPIB')
import datetime
import threading
from threading import *
import visa
from visa import constants
import time

rm = visa.ResourceManager('@py')

card = rm.open_resource('TCPIP::10.0.1.8::1234::SOCKET',
                                     write_termination='\n',
                                     read_termination='\n')
card.timeout = 1

card.write('++mode 1')
card.write('++eot_enable 0')
card.write('++eot_char 10')

card.write('++eos 1')
card.write('++eoi 1')

card.write('++read_tmo_ms 3000')
#card.write('++read eoi')

#card.write('++addr 8')
#card.write('++auto 0')

print('konfig1')

#card.write('++clr')
#card.write('++read eoi')
#buff = card.read()
#print('read0...: ', buff)


card.write('++addr 8')
card.write('++auto 0')
#buff = card.write('REQER')
#print('write1.: ', buff)
#time.sleep(1.5)
card.write('++read 10')
buff = card.read()
print('read1..: ', buff)
print('---------------------')
time.sleep(30.5)

print('konfig2')

card.write('++addr 8')
card.write('++auto 0')
buff = card.write('REQDTN')
print('write2.: ', buff)
time.sleep(1.5)
card.write('++read 10')
buff = card.read()
print('read2..: ', buff)
print('---------------------')
time.sleep(1.5)



card.write('++addr 8')
card.write('++auto 0')
buff = card.write('REQDT')
print('write3.: ', buff)
time.sleep(1.5)
card.write('++read 10')
buff = card.read()
print('read3..: ', buff)
print('---------------------')
time.sleep(1.5)
