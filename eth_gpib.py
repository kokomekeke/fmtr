print('IMPORT ETH_GPIB')

import datetime
import threading
from threading import *
import time

import visa
from visa import *

lock = threading.Lock()


class ResourceManager(Thread):
    def __init__(self, backend):
        global be
        be = backend
        Thread.__init__(self)
        print('eth gpib card')

        # global ip_add
        # ip_addr=ip_add
        rm = visa.ResourceManager(backend)

        print('============================================================')
        print('ITT PÉDÁNYOSODIK AZ ETH_GPIB')
        print('============================================================')

    def list_resources(self):
        rm = visa.ResourceManager(be)

        list_res = rm.list_resources()
        return list_res

    def gpib_virtual_pipe(self, ip_address, port, ip_address_1, port1):
        global ip_addr
        ip_addr = ip_address
        global ip_addr_1
        ip_addr_1 = ip_address_1

        global prt
        prt = port
        global prt1
        prt1 = port1

        print('============================================================')
        print('ITT ÁLLÍTJUK BE AZ ETH_GPIB ADATAIT')
        print('GPIB0: %s:%s' % (ip_addr, port))
        print('GPIB1: %s:%s' % (ip_addr_1, port1))
        print('============================================================')

    class open_resource(Thread):

        def __init__(self, addr, read_termination, write_termination):

            Thread.__init__(self)
            rm = visa.ResourceManager(be)
            self.parity = 'constants.Parity.none'

            self.baud_rate = 120
            self.data_bits = 8

            # print(gpib_dec)
            global gpib_d
            gpib_first = addr.split('::')
            self.gpib_d = gpib_first[0]

            print('first char of the addr:' + str(self.gpib_d[0]))

            if (self.gpib_d == ('GPIB2')):

                print('2 board init')
                ip_addr='10.0.1.8'
                lock.acquire()
                self.card = rm.open_resource('TCPIP::' + ip_addr + '::' + prt + '::SOCKET', write_termination='\n',
                                             read_termination='\n')

                self.card.timeout = 30000
                addr = addr.split('::')
                addr = addr[1]


                self.card.write('++eos 3')
                self.card.write('++eoi 1')
                self.card.write('++read_tmo_ms 3000')
                self.card.write('++addr 18')
                self.card.write('++eot_enable 0')
                self.card.write('++mode 1')
                self.card.write('++read eoi')
                self.addressing = '++addr ' + str(addr)

                self.card.write(self.addressing)

                # buff = self.card.query('++read eoi')

                # print(buff)
                lock.release()

            elif (self.gpib_d == ('GPIB1')):
                print('1 board init')

                lock.acquire()
                ip_addr_1 = '10.0.1.8'
                self.card = rm.open_resource('TCPIP::' + str(ip_addr_1) + '::' + prt + '::SOCKET',
                                             write_termination='\n',
                                             read_termination='\n')

                self.card.timeout = 30000
                addr = addr.split('::')
                addr = addr[1]

                print('1 board addr:' + str(addr) + str(ip_addr_1))

                self.card.write('++mode 1')
                self.card.write('++eot_enable 0')
                self.card.write('++eot_char 10')

                self.card.write('++eos 1')
                self.card.write('++eoi 1')

                self.card.write('++read_tmo_ms 3000')

                self.card.write('++addr 8')
                self.card.write('++read 10')

                self.addressing = '++addr ' + str(addr)
                self.card.write(self.addressing)

                #buff = self.card.query('++read eoi')

                #print(buff)

                print("end of 1 board init")

                lock.release()

            elif (self.gpib_d == ('GPIB0')):
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=write_termination)

                self.card.timeout = 200000


            elif (self.gpib_d[0] == ('A')):
                print('params of rot tty:'+str(read_termination)+','+str(write_termination)+','+str(addr))


                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=write_termination)
                self.card.baud_rate = int(9600)
                self.card.timeout = 200000
                self.card.data_bits = 8

                print('actual card:'+str(self.card))

                # FIXME: ez windowson szerintetek hogy fog érvényesulni? Vagy ez csak linux specifikus?
                if self.gpib_d == 'ASRL/dev/ttyS1':  # for ek instrument
                    constants.VI_ATTR_ASRL_FLOW_CNTRL
                    constants.VI_ASRL_FLOW_RTS_CTS

                self.card.timeout = 200000

            else:

                print('actual general addr' + str(addr))
                self.card = rm.open_resource(addr, read_termination=read_termination,
                                             write_termination=write_termination)

                self.card.timeout = 200000

        def write(self, string_wr):


            if (self.gpib_d == ('GPIB2')):


                print('2 board write'+ str(string_wr))
                lock.acquire()

                print('gpib write cmd:' + str(self.addressing))

                self.card.write(self.addressing)
                self.card.write('++auto 0')

                self.card.write(string_wr)

                self.card.write('++auto 1')

                lock.release()

            elif (self.gpib_d == ('GPIB1')):

                print('1 board write'+ str(string_wr))
                lock.acquire()

                print('gpib write cmd:' + str(self.addressing))

                self.card.write(self.addressing)

                self.card.write('++auto 0')

                self.card.write(string_wr)

                #self.card.write('++auto 1')

                lock.release()
                print('send message to fft:' + str(string_wr))

            elif (self.gpib_d[0] == ('A')):
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits

                if self.parity == "Patity.odd":
                    self.card.parity = constants.Parity.odd

                if self.parity == "Parity.none":
                    self.card.parity = constants.Parity.none

                if self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even

                constants.VI_ATTR_ASRL_FLOW_CNTRL
                constants.VI_ASRL_FLOW_RTS_CTS

                self.card.parity = constants.Parity.odd
                #self.card.baud_rate = 2400
                #self.card.data_bits = 7
                self.card.write(string_wr)

            else:
                self.card.write(string_wr)

            return 'succes'

        def query(self, string_qr):
            print('query'+str(datetime.datetime.now()) + ' ' + string_qr)

            if (self.gpib_d == ('GPIB2')):
                print('2 board query'+str(string_qr))

                lock.acquire()

                self.card.write('++auto 1')

                self.read_str = self.card.query(string_qr)  # you can not interrupt this queu...

                lock.release()

                print(str('qr result') + ',' + str(self.read_str) + ',' + str(string_qr))

            elif (self.gpib_d == ('GPIB1')):
                print('1 board query:'+str(string_qr))

                lock.acquire()
                #a query itt van megcsinalva egy write/read kombinacioban de vszeg ezt sem lehet ilyen gyorsan kiadni a muszernek...
                self.card.write('++addr 8')
                self.card.write('++auto 0')

                #self.read_str = self.card.query(string_qr)  # you can not interrupt this queu...
                buff = self.card.write(string_qr)
                print('query write return...:', buff)
                time.sleep(0.5)
                self.card.write('++read 10')
                self.read_str = self.card.read()
                print('REQDT1...:', self.read_str)
                time.sleep(0.5)
                self.card.write('++read 10')
                self.read_str = self.card.read()
                print('REQDT2...:', self.read_str)
                time.sleep(0.5)

                lock.release()

                print('query answer 1:'+str(self.read_str))
                # print(str('qr result') + ',' + str(self.read_str)+','+str(string_qr))


            elif (self.gpib_d[0] == ('A')):
                print(
                    'serial initialisation:' + str(self.baud_rate) + ',' + str(self.data_bits) + ',' + str(self.parity))

                #TODO javítani kell, hogy ne innen vegye a cardot!!!
                rm=visa.ResourceManager('@py')
                #self.card = rm.open_resource('ASRL/dev/ttyS0::INSTR', read_termination='\r\n', write_termination='\r\n')
                self.card.baud_rate = int(self.baud_rate)
                self.card.timeout = 200000
                self.card.data_bits = self.data_bits
                if self.parity == "Parity.odd":
                    self.card.parity = constants.Parity.odd

                elif self.parity == "Parity.none":
                    self.card.parity = constants.Parity.none

                elif self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even
                else:

                    print('the inst has not get parity:' + str(self.parity))

                print('actual card:' + str(self.card))
                #self.card.baud_rate = 2400
                #self.card.data_bits = 7
                self.read_str = self.card.query(string_qr)

            else:

                self.read_str = self.card.query(string_qr)

            return self.read_str

        def read(self):


            print('first char of the addr rd:' + str(self.gpib_d[0]))

            if (self.gpib_d == ('GPIB2')):
                print('2 board read')

                # buff = self.card.query('++read eoi')

                lock.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock.release()

            elif (self.gpib_d == ('GPIB1')):
                print('1 board read')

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

                if self.parity == "Parity.none":
                    self.card.parity = constants.Parity.none

                if self.parity == "Parity.even":
                    self.card.parity = constants.Parity.even
                self.read_str = self.card.read()

            else:
                self.read_str = self.card.read()

            return self.read_str

        def srq_wait(self):
            #this function
            print('first char of the addr srq:' + str(self.gpib_d[0]))

            if (self.gpib_d == ('GPIB2')):
                print('2 board srq')

                # buff = self.card.query('++read eoi')

                lock.acquire()
                srq=0
                while srq==0:
                    self.card.write('++srq')
                    srq = self.card.read()
                    time.sleep(0.1)

                lock.release()

            elif (self.gpib_d == ('GPIB1')):
                print('1 board srq')

                # buff = self.card.query('++read eoi')

                lock.acquire()

                srq = 0
                while srq == 0:
                    srq=int(self.card.get_visa_attribute(visa.constants.VI_ATTR_GPIB_SRQ_STATE))
                    print('act srq:'+str(srq))
                    time.sleep(0.01)

                lock.release()

            else:
                print('there is no available srq')
