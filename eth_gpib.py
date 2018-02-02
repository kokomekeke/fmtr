import visa
import time
from pyvisa.resources import Resource
from threading import *
import datetime
from pyvisa import constants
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

            # print(gpib_dec)
            global gpib_d
            self.gpib_d =addr

            if (self.gpib_d[0] == ('G')):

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
                self.card.write('++read eoi')
                self.addressing = '++addr ' + str(addr)

                self.card.write(self.addressing)
                lock.release()

            elif (self.gpib_d[0] == ('A')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000

            else:
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=read_termination)
                self.card.timeout = 200000



        def write(self, string_wr):

            if (self.gpib_d[0] == ('G')):
                lock.acquire()
                # buff = self.card.query('++read eoi')
                self.card.write('++auto 0')

                self.card.write(string_wr)

                lock.release()

            elif (self.gpib_d[0] == ('A')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits

                if self.parity == "Patity.odd":
                    self.card.parity = constants.Parity.odd

                if self.parity== "Parity.none":
                    self.card.parity = constants.Parity.none

                if self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even


                self.card.write(string_wr)

            else:
                self.card.write(string_wr)

            return 'succes'

        def query(self, string_qr):
            print(str(datetime.datetime.now()) + ' '+string_qr)
            # print(self.gpib_d)


            if (self.gpib_d[0] == ('G')):

                # buff = self.card.query('++read eoi')
                lock.acquire()

                self.card.write('++auto 0')

                self.card.write(string_qr)

                self.card.write('++auto 1')

                self.read_str = self.card.read()  # you can not interrupt this queu...

                lock.release()

                print(str(datetime.datetime.now()) + ' ' + str(self.read_str))


            elif (self.gpib_d[0] == ('A')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                if self.parity == "Patity.odd":
                    self.card.parity = constants.Parity.odd

                if self.parity== "Parity.none":
                    self.card.parity = constants.Parity.none

                if self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even
                self.read_str = self.card.query(string_qr)


            else:

                self.read_str = self.card.query(string_qr)


            return self.read_str

        def read(self):

            if (self.gpib_d[0] == ('G')):

                # buff = self.card.query('++read eoi')

                lock.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock.release()

            elif (self.gpib_d[0] == ('A')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                if self.parity == "Patity.odd":
                    self.card.parity = constants.Parity.odd

                if self.parity== "Parity.none":
                    self.card.parity = constants.Parity.none

                if self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even
                self.read_str=self.card.read()

            else:
                self.read_str = self.card.read()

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



