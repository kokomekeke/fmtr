import visa
import time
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

            self.baud_rate = 120
            self.data_bits = 8

            gpib_dec = addr.split('::')
            gpib_dec = str(gpib_dec[0])
            # print(gpib_dec)
            global gpib_d
            self.gpib_d = gpib_dec

            if (self.gpib_d == ('TCPIP')):
                # print(addr)
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=write_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('TCPIP0')):

                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('TCPIP1')):
                # print(addr)
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL/dev/ttyS0')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL/dev/ttyS1')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL/dev/ttyS2')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS3')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS4')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS5')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS6')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS7')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRL/dev/ttyS8')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            elif (self.gpib_d == ('ASRLCOM0')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM1')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM2')):
                self.card = rm.open_resource(addr, read_termination=str(read_termination),
                                             write_termination=str(write_termination))

                '''

                self.card.baud_rate=self.baud_rate
                print('ez a fo baud'+str(self.baud_rate))
                self.card.timeout = 200000
                self.card.data_bits = 7
                self.card.parity = constants.Parity.odd

                '''


            elif (self.gpib_d == ('ASRLCOM3')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM4')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM5')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM6')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM7')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM8')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRLCOM9')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL1')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL2')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL3')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL4')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL5')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL6')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL7')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL8')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000
            elif (self.gpib_d == ('ASRL9')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000


            else:

                lock.acquire()
                self.card = rm.open_resource('TCPIP::' + ip_addr + '::' + prt + '::SOCKET', write_termination='\n',
                                             read_termination='\n')

                self.card.timeout = 30000
                addr = addr.split('::')
                addr = addr[1]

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

                self.addressing = '++addr ' + str(addr)

                self.card.write(self.addressing)
                lock.release()
        '''
        @property
        def baud_rate_config(self):
            print('ez a baud:'+str(self.baud_rate))
            self.card.baud_rate=self.baud_rate
            return (self.baud_rate)
        '''

        def write(self, string_wr):

            # print('ez az iras'+str(self.gpib_d))
            # print('ez a baud_rete:'+str(self.baud_rate))

            if (self.gpib_d == ('TCPIP')):
                self.card.write(string_wr)
            elif (self.gpib_d == ('TCPIP0')):
                self.card.write(string_wr)
            elif (self.gpib_d == ('TCPIP1')):
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS1')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL/dev/ttyS8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRL1')):
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRL9')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRLCOM0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)

            elif (self.gpib_d == ('ASRLCOM1')):
                self.card.write(string_wr)
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
            elif (self.gpib_d == ('ASRLCOM2')):

                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity

                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)
            elif (self.gpib_d == ('ASRLCOM9')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.card.write(string_wr)


            else:
                lock.acquire()
                # buff = self.card.query('++read eoi')
                self.card.write('++auto 0')

                self.card.write(string_wr)

                lock.release()

            return 'succes'

        def query(self, string_qr):
            print(str(datetime.datetime.now()) + ' '+string_qr)
            # print(self.gpib_d)


            if (self.gpib_d == ('TCPIP')):
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('TCPIP0')):
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('TCPIP1')):
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS1')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL/dev/ttyS8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                sself.read_str = self.card.query(string_qr)


            elif (self.gpib_d == ('ASRL0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRL1')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity

                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRL9')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRLCOM0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)

            elif (self.gpib_d == ('ASRLCOM1')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)
            elif (self.gpib_d == ('ASRLCOM9')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.query(string_qr)


            else:
                # buff = self.card.query('++read eoi')
                lock.acquire()

                self.card.write('++auto 0')

                self.card.write(string_qr)

                self.card.write('++auto 1')

                self.read_str = self.card.read()  # you can not interrupt this queu...

                lock.release()

                print(str(datetime.datetime.now()) + ' ' + str(self.read_str))

            return self.read_str

        def read(self):

            if (self.gpib_d == ('TCPIP')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('TCPIP0')):
                self.read_str = self.card.read()

            elif (self.gpib_d == ('TCPIP1')):
                self.read_str = self.card.read()



            elif (self.gpib_d == ('ASRL/dev/ttyS0')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str=self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS1')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS3')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS4')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS5')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS6')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS7')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRL/dev/ttyS8')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRLCOM0')):
                self.read_str = self.card.read()

            elif (self.gpib_d == ('ASRLCOM1')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM3')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM4')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM5')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM6')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM7')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM8')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRLCOM9')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL1')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL2')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                self.card.parity = self.parity
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL3')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL4')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL5')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL6')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL7')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL8')):
                self.read_str = self.card.read()
            elif (self.gpib_d == ('ASRL9')):
                self.read_str = self.card.read()

            else:
                # buff = self.card.query('++read eoi')

                lock.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock.release()

            return self.read_str

        '''
        class Parity(enum.IntEnum):
            """The parity types to use with every frame transmitted and received on a serial session.
            """
            none = VI_ASRL_PAR_NONE
            odd = VI_ASRL_PAR_ODD
            even = VI_ASRL_PAR_EVEN
            mark = VI_ASRL_PAR_MARK
            space = VI_ASRL_PAR_SPACE
        '''



