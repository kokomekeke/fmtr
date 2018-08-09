import random

print('IMPORT ETH_GPIB')
import ping
import datetime
import threading
from threading import *
import time
import visa
import app
from visa import constants as constants_visa




lock1 = threading.Lock()
lock2 = threading.Lock()


#TODO get the status with ICMP
def test_resource_manager_1():
    if app.kernel().app.config['RESOURCE_MANAGER'] == 'eth_gpib':
        return app.kernel().service('rm').test_1()
    else:
        return 'VISA'

def test_resource_manager_2():
    if app.kernel().app.config['RESOURCE_MANAGER'] == 'eth_gpib':
        return app.kernel().service('rm').test_1()
    else:
        return 'VISA'


class Status_request():
    def __init__(self, ip_address, port, ip_address_1, port1):
        global ip_addr
        ip_addr = ip_address
        global ip_addr_1
        ip_addr_1 = ip_address_1

        global prt
        prt = port
        global prt1
        prt1 = port1

    def get_status_1(self):
        lock2.acquire()
        status_1 = ping.verbose_ping(str(ip_addr))
        time.sleep(0.2)
        lock2.release()
        return status_1

    def get_status_2(self):
        lock1.acquire()
        status_2 = ping.verbose_ping(str(ip_addr_1))
        time.sleep(0.2)
        lock1.release()
        return status_2


    def reconfigurate_1(self, mac_1):
        configurator_addr=ip_addr
        print(1)
        return 0
    def reconfigurate_2(self, mac_2):
        configurator_addr_1 = ip_addr_1
        print(1)
        return 0



class ResourceManager(Thread):
    def __init__(self, backend):
        global be
        be = backend
        Thread.__init__(self)
        print('eth gpib card')

        # global ip_add
        # ip_addr=ip_add
        rm = visa.ResourceManager(be)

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



    def test_1(self):
        #lock2.acquire()
        status_1 = ping.verbose_ping(str(ip_addr))
        time.sleep(0.2)
        #lock2.release()
        ETH_GPIB_STATUS_1 = 'gip status: %s' % str(status_1)
        return ETH_GPIB_STATUS_1

    def test_2(self):
        #lock1.acquire()
        status_2 = ping.verbose_ping(str(ip_addr_1))
        time.sleep(0.2)
        #lock1.release()
        ETH_GPIB_STATUS_2 = 'gip status: %s' % str(status_2)
        return ETH_GPIB_STATUS_2

    class open_resource(Thread):

        data_bits = 8
        baud_rate = 9600
        parity = None

        def __init__(self, addr, read_termination, write_termination):

            # self.data_bits=7
            self.stop_bits = 1

            Thread.__init__(self)
            rm = visa.ResourceManager(be)
            # print(gpib_dec)
            global gpib_d
            gpib_first = addr.split('::')
            self.gpib_d = gpib_first[0]

            if (self.gpib_d == ('GPIB2')):
                # for HP!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                print('2 board init')

                lock2.acquire()
                self.card = rm.open_resource('TCPIP::' + ip_addr + '::' + prt + '::SOCKET', write_termination='\n',
                                             read_termination='\n')

                self.card.timeout = 30000
                addr = addr.split('::')
                addr = addr[1]

                self.card.write('++eos 3')
                self.card.write('++eoi 1')
                self.card.write('++read_tmo_ms 3000')
                # self.card.write('++addr 18')
                self.card.write('++eot_enable 0')
                self.card.write('++mode 1')
                self.card.write('++read eoi')

                # TODO not need addr when you open the resource
                self.addressing = '++addr ' + str(addr)
                self.card.write(self.addressing)

                # buff = self.card.query('++read eoi')

                # print(buff)
                lock2.release()

            elif (self.gpib_d == ('GPIB1')):
                # for FFT!!!!!!!
                print('1 board init')

                lock1.acquire()

                self.card = rm.open_resource('TCPIP::' + str(ip_addr_1) + '::' + prt + '::SOCKET',
                                             write_termination='\n',
                                             read_termination='\n')

                self.card.timeout = 30000
                addr = addr.split('::')
                addr = addr[1]

                print('1 board addr:' + str(addr) + str(ip_addr_1))

                self.card.write('++mode 1')
                self.card.write('++eot_enable 1')
                self.card.write('++eot_char 10')

                self.card.write('++eos 1')
                self.card.write('++eoi 1')

                self.card.write('++read_tmo_ms 3000')

                # self.card.write('++addr 8')
                self.card.write('++read 10')

                # TODO not need addr when you open the resource
                self.addressing = '++addr ' + str(addr)
                self.card.write(self.addressing)

                # buff = self.card.query('++read eoi')

                # print(buff)

                print("end of 1 board init")

                lock1.release()

            else:

                # TODO redirect to pyvisa, everything except eth_gpib
                self.card = rm.open_resource(str(addr), write_termination=write_termination,
                                             read_termination=read_termination)

                print('addr:' + str(addr) + ',' + str(ascii(write_termination)) + ',' + str(ascii(read_termination)))

                # Does not bother if we employ for ip socket or simply gpib card
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                print('act data bits:' + str(self.data_bits))
                # self.card.stop_bits=int(self.stop_bits)
                # parity bit not need to directly match with the card!

                self.card.timeout = 20000

        def write(self, string_wr):

            if (self.gpib_d == ('GPIB2')):
                # for hp!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                lock2.acquire()

                app.kernel().app.logger.warning("eth gpib for hp addr:" + str(self.addressing))

                self.card.write(self.addressing)

                self.card.write('++auto 0')

                self.card.write(string_wr)

                # self.card.write('++auto 1')

                lock2.release()

            elif (self.gpib_d == ('GPIB1')):
                # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                lock1.acquire()

                self.card.write(self.addressing)
                time.sleep(0.5)

                self.card.write('++auto 0')

                self.card.write(string_wr)

                # self.card.write('++auto 1')

                lock1.release()


            else:
                # TODO redirect to pyvisa or define all constants
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.card.write(str(string_wr))

            return 'succes'

        def query(self, string_qr):
            print('query' + str(datetime.datetime.now()) + ' ' + string_qr)

            if (self.gpib_d == ('GPIB2')):
                print('2 board query' + str(string_qr))
                # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                lock2.acquire()

                self.card.write('++eos 3')
                self.card.write('++eoi 1')
                self.card.write('++read_tmo_ms 3000')
                # self.card.write('++addr 18')
                self.card.write('++eot_enable 0')
                self.card.write('++mode 1')
                # self.card.write('++read eoi')
                self.card.write(self.addressing)
                time.sleep(0.5)

                self.card.write('++auto 0')
                self.card.write(string_qr)
                self.card.write('++read eoi')

                self.read_str = str(self.card.read())

                time.sleep(0.5)

                self.card.write('++auto 0')
                self.card.write(string_qr)
                self.card.write('++read eoi')

                self.read_str = str(self.card.read())

                time.sleep(0.5)

                self.card.write('++auto 0')
                self.card.write(string_qr)
                self.card.write('++read eoi')

                self.read_str = str(self.card.read())

                time.sleep(0.5)

                lock2.release()


            elif (self.gpib_d == ('GPIB1')):
                print('1 board query:' + str(string_qr))
                # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!

                lock1.acquire()

                # self.card.write('++mode 1')
                self.card.write('++eot_enable 1')
                self.card.write('++eot_char 10')

                self.card.write('++eos 1')
                self.card.write('++eoi 1')
                self.card.write('++read_tmo_ms 3000')

                # self.card.write('++addr 8')
                self.card.write('++read 10')
                # a query itt van megcsinalva egy write/read kombinacioban de vszeg ezt sem lehet ilyen gyorsan kiadni a muszernek...

                self.card.write(self.addressing)
                time.sleep(1)

                self.card.write('++auto 0')

                # self.read_str = self.card.query(string_qr)  # you can not interrupt this queu...
                buff = self.card.write(string_qr)
                print('query write return...:', buff)
                time.sleep(1)
                self.card.write('++read 10')
                self.read_str = self.card.read()
                print('REQDT1...:', self.read_str)
                buff = self.card.write(string_qr)

                self.card.write('++read 10')
                time.sleep(1)
                self.read_str = str(self.card.read())
                print('REQDT2...:', self.read_str)
                time.sleep(0.5)

                lock1.release()

                print('query answer 1:' + str(self.read_str))
                # print(str('qr result') + ',' + str(self.read_str)+','+str(string_qr))

            else:
                print('trying to read from simply socket:')

                # TODO redirected to pyvisa
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.read_str = str(self.card.query(str(string_qr)))

            return self.read_str

        def read(self):
            if (self.gpib_d == ('GPIB2')):
                # buff = self.card.query('++read eoi')

                lock2.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock2.release()

            elif (self.gpib_d == ('GPIB1')):
                # buff = self.card.query('++read eoi')

                lock1.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock1.release()

            else:
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.read_str = self.card.read()

            return self.read_str

        def srq_wait(self):
            # this function
            print('first char of the addr srq:' + str(self.gpib_d[0]))

            if (self.gpib_d == ('GPIB2')):
                print('2 board srq')

                # buff = self.card.query('++read eoi')

                lock2.acquire()
                srq = 0
                while srq == 0:
                    self.card.write('++srq')
                    srq = self.card.read()
                    time.sleep(0.1)

                lock2.release()

            elif (self.gpib_d == ('GPIB1')):
                print('1 board srq')

                # buff = self.card.query('++read eoi')

                lock1.acquire()

                srq = 0
                while srq == 0:
                    srq = int(self.card.get_visa_attribute(visa.constants.VI_ATTR_GPIB_SRQ_STATE))
                    print('act srq:' + str(srq))
                    time.sleep(0.01)

                lock1.release()


            else:
                print('there is no available srq')
                print('available only on ni backend')
