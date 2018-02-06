import sys
import threading
import visa

import time

from flask import current_app

lock = threading.Lock()

class Fetch(threading.Thread):

    def __init__(self, lock1, name_str):


        self.lock = lock
        self.name_str=name_str


    def run(self, command):

        #while (1):
            self.command = command
            print('lock startted'+str(self.name_str))
            self.lock.acquire()
            #print ('lock acquired by %s' % self.name_str)
            print('measure')
            print(self.command)
            print(self.name_str)

            rm=visa.ResourceManager(current_app.config.VISA_BACKEND)

            self.card = rm.open_resource('TCPIP::10.0.2.4::1234::SOCKET', write_termination='\n',read_termination='\n')
            self.card.timeout=30000

            self.card.write('++auto 0')


            self.card.write('++eos 3')
            self.card.write('++eoi 1')
            self.card.write('++read_tmo_ms 3000')

            self.card.write('++addr 1')

            self.card.write('++eot_enable 0')
            self.card.write('++mode 1')

            self.card.write('++read eoi')

            self.addressing = '++addr ' + str(self.name_str)

            print(self.addressing)


            self.card.write(str(self.addressing))
            time.sleep(1)
            #print(self.card.query('++addr'))
            #time.sleep(10)

            #here query the command

            #print('ez a cim'+str(self.card.query('++addr')))

            self.card.write('++auto 0')

            self.card.write(str(self.command))

            self.card.write('++auto 1')

            self.read_str = self.card.read()  # you can not interrupt this queu...

            print(self.read_str)

            self.card.write('++auto 0')

            self.card.write(str(self.command))

            self.card.write('++auto 1')

            self.read_str = self.card.read()  # you can not interrupt this queu...

            print(self.read_str)

            #time.sleep(4)
            #release the actual thread


            self.lock.release()

