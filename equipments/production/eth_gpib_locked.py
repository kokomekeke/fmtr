import visa
import time

from flask import current_app
from pyvisa.resources import Resource
from threading import *
import os
import datetime
from pyvisa import constants
import enum
import threading

lock = threading.Lock()

class ResourceManager(Thread):
    def __init__(self, backend):
        global be
        be = backend
        Thread.__init__(self)


        # global ip_add
        # ip_addr=ip_add
        rm = visa.ResourceManager(backend)

        # self.card = rm.open_resource(port + '::INSTR', read_termination='\n', write_termination='\r\n')

    def list_resources(self):
        rm = visa.ResourceManager(be)

        list_res = rm.list_resources()
        return list_res

    def gpib_virtual_pipe(self, ip_address, port):
        global ip_addr
        ip_addr = ip_address

        global prt
        prt = port

    class open_resource(Thread):

        def __init__(self, addr, read_termination, write_termination):


            Thread.__init__(self)
            rm = visa.ResourceManager(be)
            self.parity = 'constants.Parity.none'



            gpib_dec = addr.split('::')
            gpib_dec = str(gpib_dec[0])
            # print(gpib_dec)
            global gpib_d
            self.gpib_d = gpib_dec



            print('define card')


            addr = addr.split('::')
            addr = addr[1]



            self.addressing = '++addr ' + str(addr)

            print(self.addressing)

        '''
        @property
        def baud_rate_config(self):
            print('ez a baud:'+str(self.baud_rate))
            self.card.baud_rate=self.baud_rate
            return (self.baud_rate)
        '''

        def write(self, string_wr):


            lock.acquire()

            self.card.write('++auto 0')
            self.card.write('++eos 3')
            self.card.write('++eoi 1')
            self.card.write('++read_tmo_ms 3000')
            self.card.write('++addr 8')
            self.card.write('++eot_enable 0')
            self.card.write('++mode 1')

                # card.write('++spoll 18')

                # card.write('++read eoi') #not allowed, it can be cause disturbance
                # print(trac)
            i = 0

            self.card.write('++read eoi')

            self.card.write(self.addressing)
            self.card.write(self.addressing)


            # buff = self.card.query('++read eoi')
            self.card.write('++auto 0')

            self.card.write(string_wr)

            lock.release()

            return 'succes'

        def query(self, string_qr, gpib_addr):
            self.act_addr=gpib_addr
            self.string_qr=string_qr

            print('block startted'+str(gpib_addr))


            lock.acquire()
            rm=visa.ResourceManager(current_app.config.VISA_BACKEND)
            self.card = rm.open_resource('TCPIP::' + ip_addr + '::' + prt + '::SOCKET', write_termination='\n',                                             read_termination='\n')

            self.card.timeout = 30000
            # buff = self.card.query('++read eoi')
            self.card.write('++auto 0')
            self.card.write('++eos 3')
            self.card.write('++eoi 1')
            self.card.write('++read_tmo_ms 3000')
            self.card.write('++addr 1')
            self.card.write('++eot_enable 0')
            self.card.write('++mode 1')

                # card.write('++spoll 18')

                # card.write('++read eoi') #not allowed, it can be cause disturbance
                # print(trac)
            i = 0

            self.card.write('++read eoi')

            print('adott inst aktualis addr'+self.act_addr)
            self.card.write(self.act_addr)

            time.sleep(1)
            '''
            self.card.write('++auto 0')

            self.card.write(self.string_qr)

            self.card.write('++auto 1')

            self.read_str = self.card.read()  # you can not interrupt this queu...

            print(str(self.act_addr)+str(self.addressing)+str(self.read_str))
            '''

            self.card.write('++auto 0')

            self.card.write(self.string_qr)

            self.card.write('++auto 1')

            self.read_str = self.card.read()  # you can not interrupt this queu...

            print('sikeres read')


            lock.release()

            return self.read_str



