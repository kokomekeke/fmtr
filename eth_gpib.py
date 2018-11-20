import random
import subprocess
print('IMPORT ETH_GPIB')
import datetime
import threading
import serial
from threading import *
import time
import visa
import app
import socket
import ipaddress
from visa import constants as constants_visa

lock1 = threading.Lock()
lock2 = threading.Lock()
lock3 = threading.Lock()

read_termination=None
write_termination=None

#TODO get the status with ICMP, for all host
def test_resource_manager(current_ip_addr):
    if app.kernel().app.config['RESOURCE_MANAGER'] == 'eth_gpib':
        return app.kernel().service('rm').test(current_ip_addr)
    else:
        return 3 # == 'VISA'



class ResourceManager(Thread):
    backend_for_phy = backend=''
    first_card_addr=''
    first_card_port=''
    second_card_addr=''
    second_card_port=''
    def __init__(self, backend):
        self.backend=ResourceManager.backend_for_phy=backend
        Thread.__init__(self)

        global backend_for_later
        rm = visa.ResourceManager(self.backend)

    def list_resources(self):
        rm = visa.ResourceManager(self.backend)

        list_res = rm.list_resources()
        return list_res

    def gpib_virtual_pipe(self, first_card_addr, first_card_port, second_card_addr, second_card_port):
        ResourceManager.first_card_addr=first_card_addr
        ResourceManager.first_card_port=first_card_port
        ResourceManager.second_card_addr=second_card_addr
        ResourceManager.second_card_port=second_card_port

        #print('============================================================')
        #print('ITT ÁLLÍTJUK BE AZ ETH_GPIB ADATAIT')
        #print('GPIB0: %s:%s' % (ResourceManager.first_card_addr, ResourceManager.first_card_port))
        #print('GPIB1: %s:%s' % (ResourceManager.second_card_addr, ResourceManager.second_card_port))
        #print('============================================================')

    @staticmethod
    def test(addr_to_check):
        #print('addr before validation:'+str(addr_to_check))

        try:
            addr_valid = ipaddress.ip_address(addr_to_check)
            #print('addr_valid:' + str(addr_valid) + ',' + str(addr_to_check))
            #print('accepted addr:' + str(addr_to_check))
            try:
                status = int(not subprocess.check_call(['ping', '-c1', str(addr_to_check)],
                                                        stdout=subprocess.DEVNULL,
                                                        stderr=subprocess.DEVNULL))
            except:
                status = 0
        except ValueError:

            #carry out the test for non-IP addresses
            #TODO we can using the simple resource manager, valid only GPIB instruments on PCI
            #TODO for serial instruments we should check it via Pyserial
            #print('NOT an IP instrument!')



            #TODO select by resources!!! separete into SERIAL/GPIB
            if len(addr_to_check)<=2:
                #print('GPIB addr:'+str(len(addr_to_check)))
                #TODO useing by normal resources for GPIB
                gpib_addr=int(addr_to_check)
                #print('gpib add for check:'+str(gpib_addr))
                curr_manager=ResourceManager('@py')
                try:
                    aval_resources=(curr_manager.list_resources())
                    #TODO sample resources
                    #aval_resources=('GPIB0::8::INSTR', 'ASRL/dev/ttyS8::INSTR', 'ASRL/dev/ttyS7::INSTR', 'ASRL/dev/ttyS6::INSTR', 'ASRL/dev/ttyS5::INSTR', 'ASRL/dev/ttyS4::INSTR', 'ASRL/dev/ttyS1::INSTR', 'ASRL/dev/ttyS0::INSTR')
                    #TODO bad resource message
                    #aval_resources=('xlhiuhgxusgxsugxszugxszugxszuxg zxsghxvsghxftzyíhwzquiq7w28w kxslkx\nuhszux')

                    #print('search in gpib' + str(aval_resources))
                    i=0
                    status = 0

                    #print('lenght of resource:'+str(len(aval_resources)))
                    for i in range(0, len(aval_resources), 1):
                                resp_resource=aval_resources[i]
                                for g_i in range(0, 4, 1):
                                    addr_form='GPIB'+str(g_i)+'::'+str(gpib_addr)+'::INSTR'
                                    if addr_form==str(resp_resource):
                                        status=1
                                        print('valid gpib addr:'+str(addr_form)+','+str(resp_resource)+','+str(status))

                    #print('exit gpib status:'+str(status))
                except:
                    app.kernel().app.logger.warning("GPIB PCI error occured")
                    status=0
            else:
                #carry out for serial instruments
                serial_address=str(addr_to_check).split('/')

                fwd_ser='/'+serial_address[1]+'/'+str(serial_address[2])
                try:
                    rm=visa.ResourceManager('@py')
                    instance=rm.open_resource(str(addr_to_check)+'::INSTR', read_termination='\r',
                                                                write_termination='\r\n')
                    parity_value='odd'
                    instance.baud_rate = 2400
                    instance.data_bits = 7
                    instance.timeout = 5000

                    # parity setting
                    # it can be "even" "odd" "none"
                    if parity_value == "odd":
                        instance.parity = visa.constants.Parity.odd

                    if parity_value == "none":
                        instance.parity = visa.constants.Parity.none

                    if parity_value == "even":
                        instance.parity = visa.constants.Parity.even



                    stat=1#str((instance.query('A00L?')))
                    print('mpl:'+str(stat))
                    if stat!='':
                        status=1
                    else:
                        status=0
                except:
                    status=0


        #print('result status:'+str(status))

        return status

    class open_resource(Thread):

        data_bits = 8
        baud_rate = 9600
        parity = None

        def __init__(self, addr, read_termination, write_termination):

            # self.data_bits=7
            self.stop_bits = 1

            Thread.__init__(self)
            rm = visa.ResourceManager(ResourceManager.backend_for_phy)
            #print('curr resouces:'+str(rm.list_resources()))
            # print(gpib_dec)
            global gpib_d
            gpib_first = addr.split('::')
            self.gpib_d = gpib_first[0]
            searced_separators = self.gpib_d.find('/')
            if searced_separators != -1:
                addr_prefix = self.gpib_d.split('/')[0]
            else:
                addr_prefix = self.gpib_d

            if (addr_prefix== ('GPIB2')):
                # for HP!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                #print('2 board init')

                lock2.acquire()
                self.card = rm.open_resource('TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET', write_termination='\n',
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

            elif (addr_prefix == ('GPIB1')):
                # for FFT!!!!!!!
                #print('1 board init')

                lock1.acquire()

                self.card = rm.open_resource('TCPIP::' + str(ResourceManager.second_card_addr) + '::' + str(ResourceManager.second_card_port) + '::SOCKET',
                                             write_termination='\n',
                                             read_termination='\n')

                addr = addr.split('::')
                addr = addr[1]

                self.card.write('++mode 1')
                self.card.write('++eot_enable 1')
                self.card.write('++eot_char 10')

                self.card.write('++eos 3')
                self.card.write('++eoi 1')

                self.card.write('++read_tmo_ms 3000')

                # self.card.write('++addr 8')
                # self.card.write('++read 10')

                # TODO not need addr when you open the resource
                self.addressing = '++addr ' + str(addr)
                self.card.write(self.addressing)

                time.sleep(0.5)
                lock1.release()

            elif (addr_prefix == ('GPIB3')):
                # for URH ws, prologix usb-gpib
                #print('1 board init')
                addr = addr.split('::')
                addr = addr[1]

                #print('GPIB3 open resource:'+str(addr))
                lock3.acquire()

                self.card = rm.open_resource('ASRL/dev/ttyUSB0::INSTR',write_termination='\r\n', read_termination='\n')
                self.card.timeout=20000

                #print('rst request')
                eos_char=str(self.card.query('++eos'))
                #print('eos char:'+str(eos_char))

                if eos_char=='':
                    #self.card.write('++rst')
                    time.sleep(15)
                    print('eos char after rst:' + str(eos_char))

                #self.card.write('++eos 3')
                self.card.write('++eos 2')  # LF
                self.card.write('++eoi 1')
                self.card.write('++read_tmo_ms 3000')
                # self.card.write('++addr 18')
                self.card.write('++eot_char 10')
                self.card.write('++eot_enable 0')
                self.card.write('++mode 1')


                #self.card.write('++eot_enable 1')

                # TODO not need addr when you open the resource
                self.addressing = '++addr ' + str(addr)
                self.card.write(self.addressing)

                time.sleep(1)

                lock3.release()

            elif addr_prefix[0]=='G':
                self.card = rm.open_resource(str(addr), write_termination='\n')

                #print('addr for gpib pci card:' + str(addr) + ',' + str(ascii(write_termination)) + ',' + str( ascii(read_termination)))

            else:

                # TODO redirect to pyvisa, everything except eth_gpib
                self.card = rm.open_resource(str(addr), read_termination=read_termination, write_termination=write_termination)

                #print('addr for other card:' + str(addr) + ',' + str(ascii(write_termination)) + ',' + str(ascii(read_termination)))

                # Does not bother if we employ for ip socket or simply gpib card
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                #print('act data bits:' + str(self.data_bits))
                self.card.timeout = 20000


        def write(self, string_wr):


            searced_separators=self.gpib_d.find('/')
            if searced_separators!=-1:
                addr_prefix=self.gpib_d.split('/')[0]
            else:
                addr_prefix=self.gpib_d

            #print('found seps:'+str(searced_separators))
            #print('curr gpib addr:' + str(addr_prefix))
            if (addr_prefix == ('GPIB2')):
                # for hp!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                lock2.acquire()

                #app.kernel().app.logger.warning("eth gpib for hp addr:" + str(self.addressing))


                self.card.write(self.addressing)

                #self.card.write('++auto 0')

                self.card.write(string_wr)

                # self.card.write('++auto 1')

                lock2.release()

            elif (addr_prefix == ('GPIB1')):
                # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                lock1.acquire()

                self.card.write(self.addressing)
                time.sleep(0.5)

                #self.card.write('++auto 0')

                self.card.write(string_wr)

                # self.card.write('++auto 1')

                lock1.release()

            elif (addr_prefix == ('GPIB3')):
                # for URH ws
                lock3.acquire()


                #print('current addr:'+str(self.addressing))
                #print('curr addr:'+str(self.query('++addr')))
                self.card.write(self.addressing)
                time.sleep(0.5)
                #self.card.write(self.addressing)
                app.kernel().app.logger.warning("eth gpib for urh:" + str(self.addressing))


                self.card.write(string_wr)

                time.sleep(0.5)
                lock3.release()


            elif addr_prefix=='ASRL':
                # TODO redirect to pyvisa or define all constants
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.card.write(str(string_wr))
            else:
                self.card.write(str(string_wr))

            return 'succes'

        def query(self, string_qr):
            #print('query' + str(datetime.datetime.now()) + ' ' + string_qr)
            searced_separators = self.gpib_d.find('/')
            if searced_separators != -1:
                addr_prefix = self.gpib_d.split('/')[0]
            else:
                addr_prefix = self.gpib_d

            if (addr_prefix == ('GPIB2')):
                #print('2 board query' + str(string_qr))
                # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                lock2.acquire()
                try:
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
                except visa.VisaIOError:
                    self.read_str='eth_gpib_query_failed'
                    app.kernel().app.logger.warning("eth gpib 2 read failed:")

                lock2.release()

            elif (addr_prefix == ('GPIB3')):
                #print('2 board query' + str(string_qr))
                # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                lock3.acquire()
                try:
                    self.card.write(self.addressing)
                    time.sleep(0.5)
                    app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                    self.card.write('++auto 0')
                    self.card.write(string_qr)
                    time.sleep(1)
                    self.card.write('++read 10')
                    #self.card.write('++auto 1')
                    time.sleep(1)
                    #self.card.write('++read eoi')
                    self.read_str=self.card.read()


                except visa.VisaIOError:
                    self.read_str='eth_gpib_query_failed'
                    app.kernel().app.logger.warning("eth gpib 3 read failed:")

                lock3.release()

            elif (addr_prefix == ('GPIB1')):
                #print('1 board query:' + str(string_qr))
                # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                lock1.acquire()
                try:
                    # self.card.write('++mode 1')


                    self.card.write(self.addressing)
                    time.sleep(1)

                    self.card.write('++auto 0')
                    self.card.write(string_qr)
                    time.sleep(1)
                    self.card.write('++read eoi')
                    self.read_str = self.card.read()

                    time.sleep(0.5)
                except visa.VisaIOError:
                    self.read_str = 'eth_gpib_query_failed'
                    app.kernel().app.logger.warning("eth gpib 2 read failed:")

                lock1.release()

                #print('query answer 1:' + str(self.read_str))
                # print(str('qr result') + ',' + str(self.read_str)+','+str(string_qr))

            elif addr_prefix=='ASRL':
                #print('trying to read from simply socket:')

                # TODO redirected to pyvisa
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.read_str = str(self.card.query(str(string_qr)))
            else:
                self.read_str = str(self.card.query(str(string_qr)))

            return self.read_str

        def read(self):
            searced_separators = self.gpib_d.find('/')
            if searced_separators != -1:
                addr_prefix = self.gpib_d.split('/')[0]
            else:
                addr_prefix = self.gpib_d
            if (addr_prefix == ('GPIB2')):
                # buff = self.card.query('++read eoi')

                lock2.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock2.release()

            elif (addr_prefix == ('GPIB1')):
                # buff = self.card.query('++read eoi')

                lock1.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock1.release()

            elif (addr_prefix == ('GPIB3')):
                # buff = self.card.query('++read eoi')

                lock3.acquire()

                self.card.write('++auto 0')

                self.card.write('++auto 1')
                self.read_str = self.card.read()

                lock3.release()

            elif (addr_prefix=='ASRL'):
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.read_str = self.card.read()
            else:
                self.read_str = self.card.read()

            return self.read_str

        def srq_wait(self):
            # this function
            #print('first char of the addr srq:' + str(self.gpib_d[0]))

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
