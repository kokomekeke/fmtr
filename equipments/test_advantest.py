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
card.write('++mode 1')

card.timeout = 30000
card.write('++eot_enable 0')
card.write('++eos 2')
card.write('++eoi 1')


card.write('++read_tmo_ms 3000')
card.write('++read eoi')


card.write('++addr 8')
card.write('++auto 0')

print('konfig')


card.write('++auto 0')
buff = card.write('REQDTN')  # you can not interrupt this queu...
print('write..: ', buff)
time.sleep(5.5)
buff = card.read()  # you can not interrupt this queu...
print('read...: ', buff)
time.sleep(5.5)
