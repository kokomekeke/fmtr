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
from app.common import AddressPeel as peel
from app.exceptions import CommunicationError, OpenError

lock1 = threading.Lock()
lock2 = threading.Lock()
lock3 = threading.Lock()

read_termination=None
write_termination=None

current_kernel = app.kernel()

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

    @staticmethod
    def test(addr_to_check):
        #print('addr before validation:'+str(addr_to_check))

        try:
            addr_valid = ipaddress.ip_address(addr_to_check)
            try:
                status = int(not subprocess.check_call(['ping', '-c 1', '-W 1', str(addr_to_check)],
                                                       stdout=subprocess.DEVNULL,
                                                       stderr=subprocess.DEVNULL))
            except:
                app.kernel().app.logger.warning("TCPIP error occured on address:"+str(addr_to_check))
                status = 0
        except ValueError:
            if len(addr_to_check)<=2:

                gpib_addr=int(addr_to_check)
                #print('gpib add for check:'+str(gpib_addr))
                curr_manager=ResourceManager('@py')
                try:
                    aval_resources=(curr_manager.list_resources())
                    #TODO sample resources
                    #aval_resources=('GPIB0::8::INSTR', 'ASRL/dev/ttyS8::INSTR', 'ASRL/dev/ttyS7::INSTR', 'ASRL/dev/ttyS6::INSTR', 'ASRL/dev/ttyS5::INSTR', 'ASRL/dev/ttyS4::INSTR', 'ASRL/dev/ttyS1::INSTR', 'ASRL/dev/ttyS0::INSTR')
                    i=0
                    status = 0
                    for i in range(0, len(aval_resources), 1):
                                resp_resource=aval_resources[i]
                                for g_i in range(0, 4, 1):
                                    addr_form='GPIB'+str(g_i)+'::'+str(gpib_addr)+'::INSTR'
                                    if addr_form==str(resp_resource):
                                        status=1
                                        print('valid gpib addr:'+str(addr_form)+','+str(resp_resource)+','+str(status))

                    #print('exit gpib status:'+str(status))
                except:
                    app.kernel().app.logger.warning("GPIB PCI error occured on address:"+str(addr_to_check))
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
                    #print('mpl:'+str(stat))
                    if stat!='':
                        status=1

                    else:
                        app.kernel().app.logger.warning("SERIAL error occured on address:"+str(addr_to_check))
                        status=0
                except:
                    status=0


        return status

    class open_resource():

        data_bits = 8
        baud_rate = 9600
        parity = constants_visa.Parity.odd
        read_termination=None
        write_termination=None
        timeout=10000
        #read_str=None


        def __init__(self, addr, read_termination, write_termination):

            rm = visa.ResourceManager(ResourceManager.backend_for_phy)
            #todo request board type and divide into specified class
            peel_proc = peel(addr)
            self.board_type = peel_proc.get_board_type()
            self.read_termination=read_termination
            self.write_termination=write_termination
            self.addr=addr

            if self.board_type=='gpib':

                #this function treat all gpib inteface types
                self.board_no = peel_proc.get_board_no()
                #self.ip_addr=peel_proc.addr_peel()
                #self.ip_port=peel_proc.get_ip_port()

                #todo later select automatically
                if int(self.board_no)==10:
                    print('curr eth gpib addr:' + str(addr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    #print('2 board init')

                    lock2.acquire()

                    try:
                        #self.card = rm.open_resource('TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET', write_termination='\n',read_termination='\n')

                        #self.card.timeout = self.timeout
                        self.ip_port=ResourceManager.first_card_port
                        self.ip_addr=ResourceManager.first_card_addr
                        self.open_resource_tcp()

                        addr_peeled=peel_proc.addr_peel()
                        #string_wr
                        self.write_tcp('++eos 3')

                        #self.card.write('++eos 3')
                        self.write_tcp('++eoi 1')
                        #self.card.write('++eoi 1')
                        self.write_tcp('++read_tmo_ms 3000')
                        #self.card.write('++read_tmo_ms 3000')
                        self.write_tcp('++eot_enable 0')
                        #self.card.write('++eot_enable 0')
                        self.write_tcp('++mode 1')
                        #self.card.write('++mode 1')
                        self.write_tcp('++read eoi')
                        #self.card.write('++read eoi')

                        self.addressing = '++addr ' + str(addr_peeled)
                        self.write_tcp(self.addressing)
                        # TODO not need addr when you open the resource

                        #self.card.write(self.addressing)

                        # buff = self.card.query('++read eoi')

                    except Exception as ex:
                        print('last status:' + str(rm.visalib.last_status))
                        current_kernel.app.logger.warning('ETH GPIB HP open resource exception occured:'+str(ex))
                        lock2.release()
                        raise OpenError

                    lock2.release()

                if int(self.board_no==11):
                    # for FFT!!!!!!!
                    #print('1 board init')
                    self.ip_addr=ResourceManager.second_card_addr
                    self.ip_port=ResourceManager.second_card_port

                    lock1.acquire()

                    try:

                        #self.card = rm.open_resource('TCPIP::' + str(ResourceManager.second_card_addr) + '::' + str(ResourceManager.second_card_port) + '::SOCKET', write_termination='\n',read_termination='\n')

                        #self.card.timeout = self.timeout

                        addr_peeled = peel_proc.addr_peel()

                        self.open_resource_tcp()

                        self.write_tcp('++mode 1')
                        #self.card.write('++mode 1')
                        self.write_tcp('++eot_enable 1')
                        #self.card.write('++eot_enable 1')
                        self.write_tcp('++eot_char 10')
                        #self.card.write('++eot_char 10')
                        self.write_tcp('++eos 3')
                        #self.card.write('++eos 3')
                        self.write_tcp('++eoi 1')
                        #self.card.write('++eoi 1')
                        self.write_tcp('++read_tmo_ms 3000')
                        #self.card.write('++read_tmo_ms 3000')


                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)
                        self.write_tcp(self.addressing)
                        #self.card.write(self.addressing)

                        time.sleep(0.5)
                    except Exception as ex:
                        print('last status:' + str(rm.visalib.last_status))
                        current_kernel.app.logger.warning('ETH GPIB FFT open resource exception occured:'+str(ex))
                        lock1.release()
                        raise OpenError


                    lock1.release()

                if int(self.board_no)==20:
                    # for URH ws, prologix usb-gpib
                    #print('1 board init')
                    addr_peeled = peel_proc.addr_peel()

                    #print('GPIB3 open resource:'+str(addr))
                    lock3.acquire()
                    try:
                        self.card = rm.open_resource('ASRL/dev/ttyUSB0::INSTR',write_termination='\r\n', read_termination='\n')
                        self.card.timeout = self.timeout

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
                        self.addressing = '++addr ' + str(addr_peeled)
                        self.card.write(self.addressing)
                    except Exception as ex:
                        print('last status:' + str(rm.visalib.last_status))
                        current_kernel.app.logger.warning('USB GPIB open resource exception occured:'+str(ex))
                        raise OpenError


                    time.sleep(1)

                    lock3.release()
                if (int(self.board_no)<=9 and int(self.board_no)>=0):
                    print('for pci-gpib cards')
                    try:
                        #allow to open when the inst not present
                        self.card = rm.open_resource(str(self.addr))
                        self.card.timeout=10000
                    except Exception as ex:
                        print('last status:' + str(rm.visalib.last_status))
                        current_kernel.app.logger.warning('PCI GPIB open resource exception occured:'+str(ex))
                        raise OpenError



            if self.board_type == 'serial':
                #serial handling
                #TODO emulate with pyserial
                '''
                self.addr=peel_proc.serial_addr_peel()
                print('ser addr:'+str(self.addr))

                self.card=serial.Serial(str(self.addr), baudrate=self.baud_rate, rtscts=1 )
                self.card.bytesize=serial.SEVENBITS
                self.card.parity=serial.PARITY_ODD
        
                self.card.close()
                '''
                try:
                    self.card = rm.open_resource(str(self.addr), read_termination=self.read_termination, write_termination=self.write_termination)
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    # print('act data bits:' + str(self.data_bits))
                    self.card.timeout = self.timeout

                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)
                except Exception as ex:
                    print('last status:'+str(rm.visalib.last_status))
                    current_kernel.app.logger.warning('SERIAL open resource exception occured:' + str(ex))
                    raise OpenError

                # Does not bother if we employ for ip socket or simply gpib card

                '''
                constants.VI_ASRL_FLOW_NONE
                constants.VI_ASRL_FLOW_XON_XOFF
                constants.VI_ASRL_FLOW_RTS_CTS
                constants.VI_ASRL_FLOW_DTR_DSR
                '''
            if self.board_type == 'tcpip':
                self.ip_addr = peel_proc.addr_peel()
                self.ip_port = peel_proc.get_ip_port()

                try:
                    #print('like open RESOURCE')
                    self.open_resource_tcp()
                except Exception as ex:
                    #print('last status:'+str(rm.visalib.last_status))
                    current_kernel.app.logger.warning('TCP/IP open resource exception occured:' + str(ex))
                    #self.card=ex
                    raise OpenError


        def write(self, string_wr):
            peel_proc = peel(self.addr)

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:
                    # for hp!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    print('write to hp with:'+str(self.timeout))
                    lock2.acquire()
                    try:
                        self.write_tcp(self.addressing)
                        #self.card.write(self.addressing)

                        #self.card.write('++auto 0')

                        wr_status=self.write_tcp(string_wr)
                        #wr_status =self.card.write(string_wr)

                        # self.card.write('++auto 1')
                    except Exception as ex_wr:
                        current_kernel.app.logger.warning('NO OPEN ETH GPIB HP resource:'+str(ex_wr))
                        lock2.release()
                        raise CommunicationError

                    lock2.release()

                if int(self.board_no) == 11:
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    lock1.acquire()

                    try:
                        self.write_tcp(self.addressing)
                        time.sleep(0.5)

                        #self.card.write('++auto 0')

                        wr_status = self.write_tcp(string_wr)
                    except Exception as ex_wr:
                        current_kernel.app.logger.warning('NO OPEN ETH GPIB FFT resource:'+str(ex_wr))
                        lock1.release()
                        raise CommunicationError

                    lock1.release()

                if int(self.board_no) == 20:
                    # for URH ws, usb-gpib
                    lock3.acquire()

                    try:
                        self.card.write(self.addressing)
                        time.sleep(0.5)
                        #self.card.write(self.addressing)
                        app.kernel().app.logger.warning("usb gpib for urh:" + str(self.addressing))

                        wr_status =self.card.write(string_wr)
                    except Exception as ex_wr:
                        current_kernel.app.logger.warning('NO OPEN USB GPIB resource:'+str(ex_wr))
                        raise CommunicationError

                    time.sleep(0.5)
                    lock3.release()

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    try:
                        wr_status =self.card.write(str(string_wr))
                    except Exception as ex_wr:
                        current_kernel.app.logger.warning('GPIB PCI wr error:'+str(ex_wr))
                        raise CommunicationError

            if self.board_type == 'serial':
                # TODO redirect to pyserial
                try:
                    self.card.parity = self.parity
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)
                    wr_status =self.card.write(str(string_wr))

                except Exception as ex_wr:

                    current_kernel.app.logger.warning('SERIAL wr error:'+str(ex_wr))
                    raise  CommunicationError
                '''
                # serial handling
                # TODO emulate with pyserial

                self.addr = peel_proc.serial_addr_peel()
                print('ser addr:' + str(self.addr))

                self.card = serial.Serial(str(self.addr), baudrate=self.baud_rate, rtscts=1)
                self.card.bytesize = serial.SEVENBITS
                self.card.parity = serial.PARITY_ODD
                self.card.write(string_wr.encode())
                self.card.write(self.write_termination.encode())
                self.card.close()
                '''

            if self.board_type == 'tcpip':
                try:
                    #todo excite maybe it contain some problem
                    self.write_tcp(string_wr)

                    '''
                    self.card.settimeout(self.timeout)

                    # s.connect((self.ip_addr, int(self.ip_port)))

                    self.card.send(string_wr.encode())

                    # print(message)
                    self.card.send(self.write_termination.encode())
                    #wr_status=self.write_tcp(self.ip_addr, self.ip_port, string_wr, self.write_termination)
                    '''
                    wr_status=1

                except Exception as ex_wr:
                    current_kernel.app.logger.warning('TCP/IP resource wr error:'+str(ex_wr))
                    wr_status=-1

                    raise CommunicationError

            return wr_status

        def query(self, string_qr):

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:

                    print('2 board query' + str(string_qr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                    lock2.acquire()
                    try:
                        self.write_tcp('++eos 3')

                        # self.card.write('++eos 3')
                        self.write_tcp('++eoi 1')
                        # self.card.write('++eoi 1')
                        self.write_tcp('++read_tmo_ms 3000')
                        # self.card.write('++read_tmo_ms 3000')
                        self.write_tcp('++eot_enable 0')
                        # self.card.write('++eot_enable 0')
                        self.write_tcp('++mode 1')
                        # self.card.write('++mode 1')
                        self.write_tcp('++auto 0')

                        self.write_tcp('++read eoi')
                        # self.card.write('++read eoi')


                        self.write_tcp(self.addressing)


                        time.sleep(0.5)

                        self.write_tcp('++auto 0')
                        self.write_tcp(string_qr)
                        self.read_str = self.query_tcp('++read eoi')

                        time.sleep(0.5)

                        self.write_tcp('++auto 0')
                        self.write_tcp(string_qr)
                        self.read_str = self.query_tcp('++read eoi')

                        print('res from read:'+str(self.read_str))

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        current_kernel.app.logger.warning('OCC error ETH GPIB HP query:' + str(ex_qr))
                        lock2.release()
                        raise CommunicationError

                    lock2.release()

                if int(self.board_no) == 20:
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



                    except Exception as ex_qr:

                        current_kernel.app.logger.warning('OCC err gpib usb query:' + str(ex_qr))
                        raise CommunicationError


                    lock3.release()

                if int(self.board_no) == 11:
                    #print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    lock1.acquire()
                    try:
                        # self.card.write('++mode 1')

                        self.write_tcp('++mode 1')
                        # self.card.write('++mode 1')
                        self.write_tcp('++eot_enable 1')
                        # self.card.write('++eot_enable 1')
                        self.write_tcp('++eot_char 10')
                        # self.card.write('++eot_char 10')
                        self.write_tcp('++eos 3')
                        # self.card.write('++eos 3')
                        self.write_tcp('++eoi 1')
                        # self.card.write('++eoi 1')
                        self.write_tcp('++read_tmo_ms 3000')
                        # self.card.write('++read_tmo_ms 3000')


                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource

                        self.write_tcp(self.addressing)



                        time.sleep(1)
                        self.write_tcp('++auto 0')
                        #self.card.write('++auto 0')
                        self.write_tcp(string_qr)
                        #self.card.write(string_qr)
                        time.sleep(1)
                        self.write_tcp('++read eoi')
                        #self.card.write('++read eoi')
                        self.read_str = self.query_tcp('++read eoi')

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        current_kernel.app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        lock1.release()
                        raise CommunicationError

                    lock1.release()
                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    print('readout from pci instr;'+str(self.card))
                    try:
                        self.read_str = str(self.card.query(str(string_qr)))
                        print('resp froom pci gpib instr;' + str(self.read_str))
                    except Exception as ex_qr:
                        current_kernel.app.logger.warning('OCC error GPIB PCI query:' + str(ex_qr))
                        raise CommunicationError

            if self.board_type == 'serial':
                #print('trying to read from simply socket:')

                # TODO redirected to pyserial
                try:
                    self.card.parity = self.parity
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)
                    self.read_str = str(self.card.query(str(string_qr)))
                except Exception as ex_qr:
                    current_kernel.app.logger.warning('OCC error SERIAL query:'+str(ex_qr))
                    raise CommunicationError

                '''
                self.addr = peel_proc.serial_addr_peel()
                print('ser addr:' + str(self.addr))

                self.card = serial.Serial(str(self.addr), baudrate=self.baud_rate, rtscts=1)
                self.card.bytesize = serial.SEVENBITS
                self.card.parity = serial.PARITY_ODD
                self.card.write(string_qr.encode())
                self.card.write(self.write_termination.encode())
                #todo read the specified string
                self.read_str=self.card.read_all()
                print('read results:'+str(self.read_str))

                self.card.close()
                '''


            if self.board_type == 'tcpip':
                    self.query_tcp(string_qr)
                    '''
                    try:
                        
                        
                        #print("TRY to read:"+str(self.write_termination))
                        #print("TRY to read:" + str(self.read_termination))

                        #s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        self.card.settimeout(self.timeout)

                        #s.connect((self.ip_addr, int(self.ip_port)))

                        self.card.send(string_qr.encode())

                        # print(message)
                        self.card.send(self.write_termination.encode())
                        time.sleep(0.01)
                        list_result = []
                        i_tmo = 0
                        read_in_str = ''
                        while (i_tmo < 1000):

                            # print(termination_char)
                            time.sleep(0.01)
                            data = self.card.recv(1000)
                            # s.close()

                            # print("".join(fragments))

                            # print("received data:", data)
                            stringdata = data.decode('utf-8')

                            list_result.append(stringdata)

                            # TODO if list_result contain tarmination break
                            if self.read_termination.encode() in data:
                                read_in_str = str(''.join(list_result)).strip(self.read_termination)
                                #print('final evaluation:' + str(read_in_str))
                                print('SWE FINISH/////////////:' + str(list_result))
                                break

                            i_tmo += 1

                        #self.card.close()
                        

                    except Exception as ex_qr:
                        current_kernel.app.logger.warning('OCC error TCP/IP query:'+str(ex_qr))
                        raise CommunicationError
                    print('/////////////:' + str(read_in_str.strip(';\r')))
                    self.read_str=read_in_str.strip(';\r')#(''.join(list_result))
                    '''

            return self.read_str


        def read(self):

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:
                    # buff = self.card.query('++read eoi')

                    lock2.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock2.release()

                if int(self.board_no) == 11:
                    # buff = self.card.query('++read eoi')

                    lock1.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock1.release()

                if int(self.board_no) == 20:
                    # buff = self.card.query('++read eoi')

                    lock3.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock3.release()

                if (int(self.board_no) <= 9 and int(self.board_no >= 0)):
                    self.read_str = self.card.read()

            if self.board_type == 'serial':
                self.card.parity = self.parity
                self.card.baud_rate = self.baud_rate
                self.card.data_bits = self.data_bits
                self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                             constants_visa.VI_ASRL_FLOW_RTS_CTS)
                self.read_str = self.card.read()
            if self.board_type == 'tcpip':
                self.read_str = self.card.read()

            return self.read_str

        def open_resource_tcp(self):

            self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.card.settimeout(self.timeout)

            self.card.connect((self.ip_addr, int(self.ip_port)))

            #self.card.close()


            return 0

        def write_tcp(self, string_wr):
            self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.card.settimeout(self.timeout)

            self.card.connect((self.ip_addr, int(self.ip_port)))

            self.card.settimeout(self.timeout)
            self.card.send(bytes(string_wr.encode()))

            self.card.send(bytes(self.write_termination.encode()))

            self.card.close()

            return 0

        def query_tcp(self, string_qr):
            #this function retrieve all the required data
            # print("TRY to read:"+str(self.write_termination))
            # print("TRY to read:" + str(self.read_termination))
            try:

                # print("TRY to read:"+str(self.write_termination))
                # print("TRY to read:" + str(self.read_termination))

                self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.card.settimeout(self.timeout)

                self.card.connect((self.ip_addr, int(self.ip_port)))

                self.card.send(string_qr.encode())

                # print(message)
                self.card.send(self.write_termination.encode())
                time.sleep(0.01)
                list_result = []
                i_tmo = 0
                read_in_str = ''
                while (i_tmo < 1000):

                    # print(termination_char)
                    time.sleep(0.01)
                    data = self.card.recv(1000)
                    # s.close()

                    # print("".join(fragments))

                    # print("received data:", data)
                    stringdata = data.decode('utf-8')

                    list_result.append(stringdata)

                    # TODO if list_result contain tarmination break
                    if self.read_termination.encode() in data:
                        read_in_str = str(''.join(list_result)).strip(self.read_termination)
                        # print('final evaluation:' + str(read_in_str))
                        print('SWE FINISH/////////////:' + str(list_result))
                        break

                    i_tmo += 1

                self.card.close()


            except Exception as ex_qr:
                current_kernel.app.logger.warning('OCC error TCP/IP query:' + str(ex_qr))
                raise CommunicationError
            print('/////////////:' + str(read_in_str.strip(str(self.read_termination))))
            self.read_str = read_in_str.strip(';\r')  # (''.join(list_result))

            return  self.read_str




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
