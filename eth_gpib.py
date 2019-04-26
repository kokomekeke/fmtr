import random
# import eventlet
import subprocess
import datetime
import threading
import serial
from threading import *
from threading import Lock, BoundedSemaphore
import time
import visa
import app
import struct
import socket
from visa import constants as constants_visa
from app.common import AddressPeel as peel
# from threading import Thread
# from threading import Lock
# import multiprocessing
#from equipments import eth_gpib_effort_test

#eth_gpib_effort_test.prologix_ver_req()



from app.exceptions import CommunicationError, OpenError

lock1 = threading.Lock()
lock2 = threading.Lock()
lock3 = threading.Lock()
lock4 = threading.Lock()
lock_tcp = threading.Lock()
lock_usb_gpib = BoundedSemaphore(1)

event2 = Event()  # for hp instrument gpib-eth adapter
event2.set()
event1 = Event()  # for fft instrument gpib-eth adapter
event1.set()
event3 = Event()
event3.set()
event_serial = Event()
event_serial.set()
event_usb_gpib = Event()
event_usb_gpib.set()
#event_usb_gpib.set() #TODO during intitialization set
#event_serial = Event()
event_serial_1 = Event()
event_serial_1.set()#TODO during intitialization set
event_serial_2 = Event()
event_serial_2.set()#TODO during intitialization set

# event_gpib_pci = Event()
# event_gpib_pci.set()

read_termination = None
write_termination = None


# current_kernel = app_kernel()


def gpib_status_request(rm, addr_to_check):
    print('curr addr to check:' + str(addr_to_check))
    # aval_resources = (rm.list_resources())
    # print('aval resources:'+str(aval_resources))
    # sample resources
    # aval_resources=('GPIB0::8::INSTR', 'ASRL/dev/ttyS8::INSTR', 'ASRL/dev/ttyS7::INSTR', 'ASRL/dev/ttyS6::INSTR', 'ASRL/dev/ttyS5::INSTR', 'ASRL/dev/ttyS4::INSTR', 'ASRL/dev/ttyS1::INSTR', 'ASRL/dev/ttyS0::INSTR')
    # TODO raise a tmo exception
    # TODO start the counter in other thread
    event3.wait()
    event3.clear()

    # print('curr addr to check:'+str(addr_to_check))
    gpib_instr = rm.open_resource(addr_to_check)
    # print('curr resources:'+str(rm.list_resources()))

    try:
        instr_state_resp = 1  # gpib_instr.query('REQDTN')
        status = 1
        print('curr point num:' + str(instr_state_resp))
    except:
        status = -1
        print('curr status:' + str(status))
    event3.set()

    gpib_instr.close()

    '''
    status=gpib_instr.get_visa_attribute(constants_visa.VI_ATTR_GPIB_REN_STATE)
    print('curr stat:'+str(status))
    print('curr stat:'+str(gpib_instr.resource_info))


    status = -1
    for i in range(0, len(aval_resources), 1):
        resp_resource = aval_resources[i]
        if addr_to_check == str(resp_resource):
            status = 1

    print('exit gpib status:' + str(status))
    '''

    return status


# TODO get the status with ICMP, for all host
def test_resource_manager(current_ip_addr):
    # print('CURR inst addr to test:' + str(current_ip_addr))
    # print('CURR resource manager:'+str(app_kernel.config['RESOURCE_MANAGER']))
    if app.kernel().app.config['RESOURCE_MANAGER'] == 'eth_gpib':
        # if resource_manager == 'eth_gpib':
        return ResourceManager.test_instrument(current_ip_addr)
    else:
        return 2  # == 'VISA'


class ResourceManager(Thread):
    backend_for_phy = backend = ''
    first_card_addr = ''
    first_card_port = ''
    second_card_addr = ''
    second_card_port = ''
    usb_card_port=''

    # print('lock2 stat res:' + str(lock2))

    def __init__(self, backend):
        self.backend = ResourceManager.backend_for_phy = backend
        Thread.__init__(self)
        rm = visa.ResourceManager(self.backend)

    def list_resources(self):
        rm = visa.ResourceManager(self.backend)

        list_res = rm.list_resources()
        return list_res

    def gpib_virtual_pipe(self, first_card_addr, first_card_port, second_card_addr, second_card_port, usb_card_port):
        ResourceManager.first_card_addr = first_card_addr
        ResourceManager.first_card_port = first_card_port
        ResourceManager.second_card_addr = second_card_addr
        ResourceManager.second_card_port = second_card_port
        ResourceManager.usb_card_port = usb_card_port

    @staticmethod
    def prologix_inst_stat_first(gpib_addr, resource_ip_addr, resource_port):

        try:

            # try to treat with tcp_write/tcp_query

            gpib_eth_card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            gpib_eth_card.connect((resource_ip_addr, int(resource_port)))

            gpib_eth_card.settimeout(10)

            gpib_inst_addr = '++addr ' + str(gpib_addr) + '\r\n'

            gpib_eth_card.send(gpib_inst_addr.encode())

            # gpib_eth_card.send(self.write_termination.encode())

            poll_instr = '++spoll ' + str(gpib_addr) + '\r\n'

            gpib_eth_card.send(poll_instr.encode())

            gpib_eth_card.send(('++status\r\n').encode())

            # time.sleep(0.01)

            data = gpib_eth_card.recv(1)  # read only 1 byte from adapter
            stringdata = data.decode('utf-8')
            read_in_str = str(stringdata)

            # print('result rd string:' + str(read_in_str))
            status_byte = int(read_in_str)
            print('status bytes first:' + str(status_byte) + 'GPIB addr:' + str(gpib_addr))

            status = 1
            gpib_eth_card.close()

        except Exception as ex_qr:
            print('CURR exc occured in first:' + str(ex_qr))
            # gpib_eth_card.close()
            status = -1

        return status

    @staticmethod
    def prologix_inst_stat_second(gpib_addr, resource_ip_addr, resource_port):

        try:

            gpib_eth_card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            gpib_eth_card.connect((resource_ip_addr, int(resource_port)))

            gpib_eth_card.settimeout(10)

            gpib_inst_addr = '++addr ' + str(gpib_addr) + '\r\n'

            gpib_eth_card.send(gpib_inst_addr.encode())

            # gpib_eth_card.send(self.write_termination.encode())

            poll_instr = '++spoll ' + str(gpib_addr) + '\r\n'

            gpib_eth_card.send(poll_instr.encode())

            gpib_eth_card.send(('++status\r\n').encode())

            # time.sleep(0.01)

            data = gpib_eth_card.recv(1)
            stringdata = data.decode('utf-8')
            read_in_str = str(stringdata).strip('\n')

            print('result rd string:' + str(read_in_str))
            status_byte = int(read_in_str)
            print('status bytes in second:' + str(status_byte) + 'GPIB addr:' + str(gpib_addr))
            status = 1
            gpib_eth_card.close()

        except Exception as ex_qr:
            print('CURR exc occured')
            status = -1

        return status



    @staticmethod
    def test(addr_to_check):
        # for IP devices

        try:

            status = int(
                not subprocess.check_call(['ping', '-c 1', '-W 1', str(addr_to_check)], stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL))
        except:
            app.kernel().app.logger.warning("TCPIP error occured on address:" + str(addr_to_check))
            status = -1

        return status

    @staticmethod
    def test_instrument(addr_to_check):
        # ONLY for VISA compatible instrumet testing
        # print('test ip inst with addr:' + str(addr_to_check))

        peel_proc = peel(addr_to_check)
        board_type = peel_proc.get_board_type()
        if board_type == 'tcpip':
            addr_to_check = peel_proc.addr_peel()
            status = ResourceManager.test(addr_to_check)

        if board_type == 'gpib':

            rm = visa.ResourceManager(ResourceManager.backend_for_phy)

            board_no = peel_proc.get_board_no()
            # print('GPIB status request')
            # todo later select automatically

            if int(board_no) == 10:
                # TODO open the eth gpib adapter during lock the port
                time.sleep(0.2)
                gpib_addr_to_check = peel_proc.addr_peel()

                # TODO wait for the other thread end
                time_bef = time.time()
                event2.wait()
                event2.clear()
                time.sleep(0.2)

                time_aft = time.time()
                # print('STATE WAITING:'+str(time_aft-time_bef))

                # print('BOARD req addr:' + str(ResourceManager.first_card_addr))
                # lock2.acquire()

                print('ACQUIRE gpib 2 in STATUS:' + str(lock2))

                try:

                    # card_resource = rm.open_resource(
                    #    'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                    #    write_termination='\n', read_termination='\n')

                    # card_resource.timeout = 30000
                    # print('END stat req GPIB')
                    # ResourceManager.prologix_inst_stat_first(gpib_addr_to_check, card_resource)

                    status = ResourceManager.prologix_inst_stat_first(gpib_addr_to_check,
                                                                      ResourceManager.first_card_addr,
                                                                      ResourceManager.first_card_port)

                except Exception as ex:
                    print('EXCEption in gpib eth state req:' + str(ex))
                    status = -1
                    # card_resource.close()
                    event2.set()
                    # lock2.release()

                # card_resource.close()
                # lock2.release()
                print('RELEASE gpib 2 in STATUS:' + str(lock2))
                event2.set()

            if int(board_no) == 11:
                # TODO open the eth gpib adapter during lock the port

                gpib_addr_to_check = peel_proc.addr_peel()
                event1.wait()
                event1.clear()
                try:

                    # card_resource = rm.open_resource(
                    #    'TCPIP::' + str(ResourceManager.second_card_addr) + '::' + str(
                    #        ResourceManager.second_card_port) + '::SOCKET',
                    #    write_termination='\n',
                    #    read_termination='\n')

                    # card_resource.timeout = 3000
                    # status = ResourceManager.prologix_inst_stat_second(gpib_addr_to_check, card_resource)

                    status = ResourceManager.prologix_inst_stat_second(gpib_addr_to_check,
                                                                       ResourceManager.second_card_addr,
                                                                       ResourceManager.second_card_port)

                except Exception as ex:
                    print('EXCEption in gpib eth state req:' + str(ex))
                    status = -1
                    event1.set()
                    # lock1.release()

                event1.set()
                # lock1.release()

            if int(board_no) == 20:
                # TODO open the USB
                gpib_addr_to_check = peel_proc.addr_peel()
                '''
                event_usb_gpib.wait()
                event_usb_gpib.clear()
                try:
                    card_resource = rm.open_resource(ResourceManager.usb_card_port, write_termination='\r',
                                                     read_termination='\n')


                    status = 1

                except Exception as ex:
                    # print('NO available resource:'+str(ex))

                    status = -1

                event_usb_gpib.set()
                '''
                status=1

            if (int(board_no) <= 9 and int(board_no) >= 0):
                # gpib_addr = peel_proc.addr_peel()
                # print('gpib add for check:'+str(addr_to_check))

                # try:
                # status=ResourceManager.gpib_status_request(rm, addr_to_check)

                # print('status:'+str(status))

                status = 1
                '''
                p=multiprocessing.Process(target=gpib_status_request(rm, addr_to_check))
                p.start()
                #strt_time=time.time()
                p.join(10)
                #stp_time=time.time()

                #print('wait till:'+str(stp_time-strt_time))
                #print('curr status from thread:'+str(p))
                '''

                """
                TODO: timeout-al?
                status = None
                with eventlet.Timeout(2, False):
                    print("within with")
                    status = gpib_status_request(rm, addr_to_check)

                status = -1 if status is None else status
                """
                status = gpib_status_request(rm, addr_to_check)

        if board_type == 'serial':
                #TODO carry out for serial instruments
                addr_to_check = peel_proc.serial_addr_peel()

                #event_serial = Event()
                #event_serial.clear()
                if addr_to_check=='/dev/ttyS0':
                    event_serial_1.wait()
                    event_serial_1.clear()

                    try:
                        '''

                        print('query on addr:' + str(addr_to_check))
                        rm=visa.ResourceManager(ResourceManager.backend_for_phy)
                        rot_instance = rm.open_resource('ASRL'+str(addr_to_check)+'::INSTR', read_termination='\r\n',
                                                                            write_termination='\r\n')

                        rot_instance.baud_rate = 9600
                        rot_instance.data_bits = 8
                        rot_instance.timeout = 2000

                        rot_instance.parity = constants_visa.Parity.none

                        act_pos = rot_instance.query('C')

                        print('act pos:'+str(act_pos))
                        '''
                        status=1

                    except Exception as ex:
                        status=-1

                        print('act pos not succ:' + str(ex))


                    event_serial_1.set()

                elif addr_to_check=='/dev/ttyS7':
                    #TODO for duodem
                    event_serial_2.wait()
                    event_serial_2.clear()

                    try:
                        card = serial.Serial(str(addr_to_check))
                        # card.bytesize = serial.SEVENBITS
                        # card.parity = serial.PARITY_ODD
                        cts_pin = card.getDSR()  # OK if instr present it is true

                        print('curr pin1 stat:' + str(cts_pin))

                        if bool(cts_pin) == True:
                            status = 1
                        else:
                            status = -1
                    except:
                        status = -1
                    event_serial_2.set()


                else:
                    print('ek request:'+str(addr_to_check))
                    try:
                        event_serial.wait()
                        event_serial.clear()

                        #TODO request serial status
                        check_ser=serial.Serial(addr_to_check)
                        #print('check_ser:'+str(check_ser.getCTS()))
                        #probably address is enough to obtaiin the proper state
                        card = serial.Serial(str(addr_to_check), rtscts=1)
                        #card.bytesize = serial.SEVENBITS
                        #card.parity = serial.PARITY_ODD
                        cts_pin=card.getCTS() #OK if instr present it is true

                        print('curr pin1 stat:' + str(cts_pin))

                        if bool(cts_pin)==True:
                            status=1
                        else:
                            status=-1
                    except:
                        status=-1
                        event_serial.set()

                    event_serial.set()


        return status


    class open_resource():

        data_bits = 8
        baud_rate = 9600
        parity = constants_visa.Parity.odd
        read_termination = None
        write_termination = None
        timeout = 100000
        # read_str=None
        eth_gpib1_cntr = 0
        eth_gpib2_cntr = 0
        agilent_cntr=0

        eth_gpib_usb_cntr = 0

        eth_gpib1_cntr_srq = 0
        pci_gpib_cntr = 0
        serial_cntr = 0


        def __init__(self, addr, read_termination, write_termination):

            # print('curr eth gpib addr:'+str(addr))

            self.rm = visa.ResourceManager(ResourceManager.backend_for_phy)
            # todo request board type and divide into specified class
            peel_proc = peel(addr)
            self.board_type = peel_proc.get_board_type()
            self.read_termination = read_termination
            self.write_termination = write_termination
            self.addr = addr
            self.tcp_lock = threading.Lock()
            self.write_lock = threading.Lock()
            self.eth_gpib1_cntr = 0
            self.eth_gpib2_cntr = 0
            self.agilent_cntr = 0

            self.eth_gpib_usb_cntr = 0

            self.eth_gpib1_cntr_srq = 0
            self.pci_gpib_cntr = 0
            self.serial_cntr = 0

            if self.board_type == 'gpib':

                # this function treat all gpib inteface types
                self.board_no = peel_proc.get_board_no()
                # self.ip_addr=peel_proc.addr_peel()
                # self.ip_port=peel_proc.get_ip_port()
                # print('CURR board no:' + str(self.board_no))
                # todo later select automatically
                if int(self.board_no) == 10:
                    # print('curr eth gpib addr:' + str(addr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    # print('2 board init')
                    event2.wait()
                    event2.clear()
                    # lock2.acquire()
                    # print('ACQUIRE gpib 2 in OPEN RES:' + str(lock2))

                    try:

                        self.ip_port = ResourceManager.first_card_port
                        self.ip_addr = ResourceManager.first_card_addr

                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        # self.card.timeout = 30000

                        addr_peeled = peel_proc.addr_peel()

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')
                        self.write_with_check('++read_tmo_ms 3000')
                        # self.card.write('++addr 18')
                        self.write_with_check('++eot_enable 0')
                        self.write_with_check('++mode 1')
                        self.write_with_check('++read eoi')

                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)
                        self.write_with_check(self.addressing)

                        # buff = self.card.query('++read eoi')


                    except Exception as ex:
                        print('last status:' + str(self.rm.visalib.last_status))
                        app.kernel().app.logger.warning('ETH GPIB HP open resource exception occured:' + str(ex))
                        # lock2.release()
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:' + str(ex))
                        event2.set()
                        raise OpenError

                    self.card.close()
                    # lock2.release()

                    # print('RELEASE gpib 2 in OPEN RES:' + str(lock2))
                    event2.set()

                if int(self.board_no) == 11:
                    # for FFT!!!!!!!
                    # print('1 board init')
                    self.ip_addr = ResourceManager.second_card_addr
                    self.ip_port = ResourceManager.second_card_port

                    # lock1.acquire()
                    event1.wait()
                    event1.clear()
                    # print('open res gpib 11 card for fft')

                    try:

                        self.card = self.rm.open_resource(
                            'TCPIP::' + str(ResourceManager.second_card_addr) + '::' + str(
                                ResourceManager.second_card_port) + '::SOCKET', write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = 300000

                        addr_peeled = peel_proc.addr_peel()

                        # self.open_resource_tcp()

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)

                        time.sleep(0.5)
                    except Exception as ex:
                        print('last status:' + str(self.rm.visalib.last_status))
                        app.kernel().app.logger.warning('ETH GPIB FFT open resource exception occured:' + str(ex))
                        # lock1.release()

                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:' + str(ex))
                        event1.set()

                        raise OpenError

                    self.card.close()
                    event1.set()
                    # lock1.release()

                if int(self.board_no) == 20:
                    # for URH ws, prologix usb-gpib
                    # print('1 board init')
                    addr_peeled = peel_proc.addr_peel()

                    # print('GPIB3 open resource:'+str(addr))
                    #TODO event_usb_gpib.wait()
                    #TODO event_usb_gpib.clear()

                    print('WAIT in open:' + str(addr_peeled) + ';status:' + str(lock_usb_gpib))
                    lock_usb_gpib.acquire()
                    print('OPEN with usb gpib on add lock:' + str(addr_peeled) + ';status:' + str(event_usb_gpib))

                    try:
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port, write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout

                        addr_peeled = peel_proc.addr_peel()

                        # self.open_resource_tcp()

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)
                    except Exception as ex:
                        print('last status:' + str(self.rm.visalib.last_status))
                        app.kernel().app.logger.warning('USB GPIB open resource exception occured:' + str(ex))

                        #TODO event_usb_gpib.set()
                        lock_usb_gpib.release()
                        raise OpenError

                    # time.sleep(1)
                    #TODO event_usb_gpib.set()
                    lock_usb_gpib.release()
                    print('OPEN with usb gpib on add release:' + str(addr_peeled) + ';status:' + str(event_usb_gpib))

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    print('for pci-gpib cards')
                    event3.wait()
                    event3.clear()
                    try:
                        # pyvisa allow to open instr when the inst is not present
                        self.card = self.rm.open_resource(str(self.addr))
                        self.card.timeout = self.timeout  # set tmo in ms

                    except Exception as ex:
                        # this only handle when there is no connected inst to gpib-pci card
                        print('last status:' + str(self.rm.visalib.last_status))
                        app.kernel().app.logger.warning('PCI GPIB open resource exception occured:' + str(ex))
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('PCI GPIB Not available xisted card:' + str(ex))
                        event3.set()
                        raise OpenError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                    event3.set()

            if self.board_type == 'serial':
                # serial handling

                event_serial = Event()
                event_serial.clear()
                try:
                    # if can not open it
                    self.card = self.rm.open_resource(str(self.addr), read_termination=self.read_termination,
                                                      write_termination=self.write_termination)
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    # print('act data bits:' + str(self.data_bits))
                    self.card.timeout = self.timeout

                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)

                    self.card.close()


                except Exception as ex:
                    print('last status:' + str(self.rm.visalib.last_status))
                    app.kernel().app.logger.warning('SERIAL open resource exception occured:' + str(ex))

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('SERIAL Not available existed card:' + str(ex))
                    event_serial.set()
                    raise OpenError

                event_serial.set()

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
                self.event_tcp = Event()  # for tcp instruments
                self.event_tcp.set()

                try:
                    self.card = self.rm.open_resource(str(self.addr), read_termination=self.read_termination,
                                                      write_termination=self.write_termination)
                    self.card.timeout = self.timeout
                except Exception as ex:
                    # print('last status:'+str(self.rm.visalib.last_status))
                    app.kernel().app.logger.warning('TCP/IP open resource exception occured:' + str(ex))
                    # self.card=ex
                    raise OpenError

        def write(self, string_wr):
            peel_proc = peel(self.addr)

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:
                    # for hp!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    # print('write to hp with:'+str(self.timeout))
                    # time.sleep(0.1)
                    event2.wait(100)
                    event2.clear()
                    time.sleep(0.1)
                    # lock2.acquire()
                    print('ACQUIRE gpib 2 in WRITE:' + str(lock2))

                    try:
                        # TODO after several run "could not connect"
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout

                        self.write_with_check('++eos 2')
                        self.write_with_check('++eoi 1')
                        self.write_with_check('++read_tmo_ms 3000')

                        self.write_with_check('++eot_enable 0')
                        '''
                        self.card.write('++eos 3')
                        self.card.write('++eoi 1')
                        self.card.write('++read_tmo_ms 3000')
                        # card.write('++addr 18')
                        '''
                        self.write_with_check('++eot_enable 0')
                        self.write_with_check('++mode 1')
                        # card.write('++read eoi')

                        self.write_with_check(self.addressing)
                        self.write_with_check('++auto 0')

                        time.sleep(0.5)

                        # self.card.write('++auto 0')

                        wr_status = self.write_with_check(string_wr)

                        '''
                        print('curr wr status hp:' + str(wr_status[1]))

                        if (wr_status[1] != constants_visa.StatusCode.success and self.eth_gpib1_cntr < 3):
                            print('get into circulating')
                            time.sleep(15)

                            self.eth_gpib1_cntr += 1
                            # todo release lock and close socket before calling
                            self.card.close()
                            event2.set()
                            self.write(string_wr)
                       
                        while i_stb < 5:
                            self.card.write(self.addressing)
                            self.card.write('++spoll ' + str(18))
                            self.stb = self.card.query('++status')

                            print('HP STB:' + str(self.stb))
                            time.sleep(1)
                            i_stb += 1
                        '''
                    except Exception as ex_wr:
                        app.kernel().app.logger.warning('NO OPEN ETH GPIB HP resource:' + str(ex_wr))
                        # lock2.release()

                        try:
                                self.card.close()
                        except:
                                app.kernel().app.logger.warning('ETH gpib hp Not available xisted card:')
                        event2.set()
                        raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH gpib hp Not available xisted card:')
                    # lock2.release()
                    event2.set()
                    print('RELEASE gpib 2 in WRITE:' + str(lock2))

                if int(self.board_no) == 11:
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock1.acquire()

                    event1.wait()
                    event1.clear()
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout
                        print('number 2 card tmo wrt:' + str(self.timeout))

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)

                        # self.card.write('++auto 0')

                        wr_status = self.write_with_check(string_wr)
                        '''
                        if (wr_status[1] != constants_visa.StatusCode.success and self.eth_gpib2_cntr < 3):
                            print('get into circulating')
                            time.sleep(15)

                            self.eth_gpib2_cntr += 1
                            # todo release lock and close socket before calling
                            self.card.close()
                            event1.set()
                            self.write(string_wr)

                        # TODO stb mask
                        
                        i_stb=0
                        while i_stb<50:
                            self.card.write(self.addressing)
                            self.card.write('++spoll ' + str(8))
                            self.stb = self.card.query('++status')

                            print('FFT STB:'+str(self.stb))
                            time.sleep(1)
                            i_stb+=1
                        # self.card.write('++auto 1')
                        '''
                    except Exception as ex_wr:
                        # TODO circulating should be outside

                        app.kernel().app.logger.warning('NO OPEN ETH GPIB FFT resource:' + str(ex_wr))
                            # lock1.release()
                        try:
                                self.card.close()
                        except:
                                app.kernel().app.logger.warning('ETH gpib fft Not available xisted card:')
                        event1.set()
                        raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH gpib fft Not available xisted card:')
                    event1.set()
                    # lock1.release()

                if int(self.board_no) == 20:
                    # for URH ws, usb-gpib
                    #TODO event_usb_gpib.wait()
                    #TODO event_usb_gpib.clear()
                    print('WAIT in write:' + str(self.addressing) + ';status:'+str(lock_usb_gpib))
                    lock_usb_gpib.acquire()
                    print('WRITE with usb gpib on add lock:'+str(self.addressing)+';status:'+str(event_usb_gpib))


                    try:

                        self.card.timeout = self.timeout
                        #print('number 2 card tmo wrt:' + str(self.timeout))

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 2') #original 3
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)

                        # self.card.write('++auto 0')

                        wr_status = self.write_with_check(string_wr)

                    except Exception as ex_wr:
                        app.kernel().app.logger.warning('NO OPEN USB GPIB resource:' + str(ex_wr))
                        #TODO event_usb_gpib.set()
                        lock_usb_gpib.release()
                        raise CommunicationError

                    time.sleep(0.5)
                    #TODO event_usb_gpib.set()
                    lock_usb_gpib.release()

                    print('WRITE with usb gpib on add release:' + str(self.addressing) + ';status:' + str(event_usb_gpib))

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    wr_status = -1
                    # self.write_lock.acquire()
                    try:
                        # print('write to pci instr')
                        event3.wait()
                        event3.clear()
                        self.card = self.rm.open_resource(str(self.addr))
                        self.card.timeout = self.timeout  # set tmo in ms
                        gpib_status = self.card.write(str(string_wr))
                        # print('curr gpib stat:'+str(gpib_status[1]))
                        if gpib_status[1] == constants_visa.StatusCode.success:
                            wr_status = 1
                            # self.write_lock.release()
                            # print('pci wrte succeded')
                            event3.set()
                        else:
                            if self.pci_gpib_cntr > int(1):
                                event3.set()
                                raise CommunicationError
                            else:
                                # print('pci write again')
                                time.sleep(15)
                                event3.set()
                                self.query(str(string_wr))
                                self.pci_gpib_cntr += 1
                            # raise CommunicationError




                    except Exception as ex_wr:
                        # this case when nothin connect to gpib-pci board
                        # self.write_lock.release()
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('GPIB PCI Not available xisted card:')
                        event3.set()
                        app.kernel().app.logger.warning('GPIB PCI wr error:' + str(ex_wr) + ';' + str(string_wr))
                        raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('GPIB PCI Not available xisted card:')
                    event3.set()

            if self.board_type == 'serial':
                # TODO redirect to pyserial
                # note: if no flow control all instructions will be accepted and return with succes
                event_serial.wait()
                event_serial.clear()
                try:

                    self.card = self.rm.open_resource(str(self.addr), read_termination=self.read_termination,
                                                      write_termination=self.write_termination)

                    self.card.timeout = self.timeout

                    self.card.parity = self.parity
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)
                    stat = self.card.write(str(string_wr))

                    self.card.close()

                    if stat[1] == constants_visa.StatusCode.success:
                        wr_status = 1
                    else:
                        raise CommunicationError


                except Exception as ex_wr:
                    event_serial.set()
                    app.kernel().app.logger.warning('SERIAL wr error:' + str(ex_wr))
                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('SERIAL Not available xisted card:')
                        event_serial.set()
                    raise CommunicationError

                event_serial.set()

            if self.board_type == 'tcpip':
                try:
                    # todo excite maybe it contain some problem
                    self.event_tcp.wait()
                    self.event_tcp.clear()

                    self.card.write(str(string_wr))

                    wr_status = 1

                except Exception as ex_wr:
                    wr_status = -1
                    self.event_tcp.set()
                    app.kernel().app.logger.warning('TCP/IP resource wr error:' + str(ex_wr))

                    raise CommunicationError

                self.event_tcp.set()

            # return wr_status
            return 1

        def query(self, string_qr):


            if self.board_type == 'gpib':
                if int(self.board_no) == 10:

                    time.sleep(0.1)
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock2.acquire()
                    event2.wait(100)
                    event2.clear()
                    time.sleep(0.1)

                    # print('ACQUIRE gpib 2 in QUERY:' + str(lock2))
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout

                        self.card.timeout = 30000

                        # todo turn off spoll
                        # print('QRY 2 begin')
                        self.write_with_check('++eos 2')
                        self.write_with_check('++eoi 1')
                        self.write_with_check('++read_tmo_ms 3000')

                        self.write_with_check('++eot_enable 0')
                        '''
                        #self.card.write('++spoll 18')
                        self.card.write('++eos 3')
                        self.card.write('++eoi 1')
                        self.card.write('++read_tmo_ms 3000')
                        # self.card.write('++addr 18')
                        self.card.write('++eot_enable 0')
                        '''
                        self.write_with_check('++mode 1')
                        # self.card.write('++read eoi')
                        self.write_with_check(self.addressing)
                        time.sleep(0.5)
                        # print('QRY 2 middle')

                        self.write_with_check('++auto 0')
                        state = self.write_with_check(string_qr)

                        # self.card.write('++read 10') #use lf
                        self.write_with_check('++read eoi')

                        self.read_str = str(self.card.read())



                        #print('res from read in hp:' + str(self.read_str))

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        # lock2.release()

                        if self.eth_gpib1_cntr > int(1):
                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                            event2.set()
                            raise CommunicationError
                        else:
                            time.sleep(15)
                            self.eth_gpib1_cntr = +1
                            event2.set()
                            self.query(string_qr)

                    # print('finish 2 board query:'+str(self.read_str))
                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                    # lock2.release()
                    event2.set()
                    # print('RELEASE gpib 2 in QUERY:' + str(lock2))

                if int(self.board_no) == 20:
                    #print('qry function in usb:' + str(string_qr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4
                    #print('curr lock in usb gpib:' + str(lock3))

                    #TODO event_usb_gpib.wait()
                    #TODO event_usb_gpib.clear()
                    lock_usb_gpib.acquire()
                    print('query usb gpib on add:' + str(self.addressing) + ';status:' + str(event_usb_gpib))
                    try:

                        self.card = self.rm.open_resource(ResourceManager.usb_card_port, write_termination='\r',
                                                          read_termination='\n')


                        self.card.timeout =100000# self.timeout

                        self.write_with_check(self.addressing)
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        #self.write_with_check('++read_tmo_ms 3000')



                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource

                        # print('open res gpib 11 addr:'+str(self.addressing))

                        #time.sleep(1)
                        print('query in usb gpib:'+str(string_qr))

                        self.card.write('++auto 0')
                        qr_begin=time.time()
                        self.card.write(str(string_qr))
                        #time.sleep(1)
                        #print('before read try to decode pck')
                        #self.write_with_check('++auto 1')
                        #self.read_str = self.card.read()
                        #time.sleep(10)
                        (self.card.write('++read eoi'))
                        self.read_str = str(self.card.read())
                        qr_end=time.time()

                        print('QRY time:'+str(qr_end-qr_begin))
                        #print('after read try to decode pck:'+str(self.read_str[0]))

                        print('DATA from instr:'+str(self.read_str))

                        time.sleep(0.5)
                    except Exception as ex_qr:

                        print('get into ex in usb gpib:' + str(ex_qr))
                        if self.eth_gpib_usb_cntr>int(1):


                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('ETH GPIB USB Not available xisted card:')
                            #TODO event_usb_gpib.set()
                            lock_usb_gpib.release()
                            raise CommunicationError
                        else:

                            time.sleep(15)

                            self.eth_gpib_usb_cntr = +1

                            #TODO event_usb_gpib.set()
                            lock_usb_gpib.release()
                            time.sleep(1)
                            self.query(string_qr)

                    #TODO event_usb_gpib.set()
                    lock_usb_gpib.release()
                    print('QUERY with usb gpib on release:' + str(self.addressing) + ';status:' + str(event_usb_gpib))

                if int(self.board_no) == 11:
                    # print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock1.acquire()
                    event1.wait(100)
                    event1.clear()
                    try:
                        # self.card.write('++mode 1')
                        '''
                        self.write_tcp('++mode 1')
                        # self.card.write('++mode 1')
                        self.write_tcp('++eot_enable 1')
                        # self.card.write('++eot_enable 1')
                        self.write_tcp('++eot_char 10')
                        # self.card.write('++eot_char 10')
                        self.tcp_lock.acquire()  #lock to current instance    self.write_tcp('++eos 3')
                        # self.card.write('++eos 3')
                        self.write_tcp('++eoi 1')
                        # self.card.write('++eoi 1')
                        self.write_tcp('++read_tmo_ms 3000')
                        # self.card.write('++read_tmo_ms 3000')
                        '''
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        #print('number 2 card tmo:' + str(self.timeout))

                        self.card.timeout = self.timeout

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # TODO not need addr when you open the resource

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)
                        time.sleep(1)

                        self.write_with_check('++auto 0')
                        self.write_with_check(string_qr)
                        time.sleep(1)
                        self.write_with_check('++read eoi')
                        self.read_str = self.card.read()

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        # lock1.release()

                        if self.eth_gpib2_cntr > 1:
                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                            event1.set()
                            raise CommunicationError
                        else:
                            time.sleep(15)
                            event1.set()
                            self.eth_gpib2_cntr = +1
                            self.query(string_qr)
                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                    # lock1.release()
                    event1.set()

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    # print('readout from pci instr;'+str(self.card))
                    event3.wait(100)
                    event3.clear()

                    try:
                        self.card = self.rm.open_resource(str(self.addr))
                        self.card.timeout = self.timeout  # set tmo in ms

                        gpib_wr_status = self.card.write(str(string_qr))
                        self.read_str = str(self.card.read())
                        # if self.eth_gpib1_cntr > int(1):
                        if gpib_wr_status[1] != constants_visa.StatusCode.success and self.read_str == '':
                            # it happens when at least 1 gpib inst is connected to the gpib-pci card
                            if self.pci_gpib_cntr > int(1):
                                try:
                                    # TODO request again
                                    self.card.close()
                                except:
                                    app.kernel().app.logger.warning('PCI GPIB Not available xisted card:')
                                event3.set()

                                raise CommunicationError
                            else:
                                time.sleep(15)
                                event3.set()
                                self.query(str(string_qr))
                                self.pci_gpib_cntr += 1


                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error GPIB PCI query:' + str(ex_qr))
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('PCI GPIB Not available xisted card:')
                        event3.set()

                        raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('PCI GPIB Not available xisted card:')
                    event3.set()
                    #print('READ res in pci:' + str(self.read_str))

            if self.board_type == 'serial':
                # print('trying to read from simply socket:')

                # TODO redirected to pyserial
                event_serial.wait(100)

                event_serial.clear()
                try:
                    self.card = self.rm.open_resource(str(self.addr), read_termination=self.read_termination,
                                                      write_termination=self.write_termination)

                    self.card.timeout = self.timeout

                    self.card.parity = self.parity
                    self.card.baud_rate = self.baud_rate
                    self.card.data_bits = self.data_bits
                    self.card.set_visa_attribute(constants_visa.VI_ATTR_ASRL_FLOW_CNTRL,
                                                 constants_visa.VI_ASRL_FLOW_NONE)

                    ser_wr_status = self.card.write(str(string_qr))
                    # time.sleep(0.3)
                    self.read_str = str(self.card.read())
                    #print('resp from read in serial:' + str(self.read_str))
                    if ser_wr_status[
                        1] != constants_visa.StatusCode.success or self.read_str == '' or self.read_str == '\r':
                        # it happens when at least 1 gpib inst is connected to the gpib-pci card
                        #print('resp from read, exc when resp null')
                        # todo call 3 times the serial interface
                        if self.serial_cntr > int(4):
                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('SERIAL Not available xisted card:')
                            event_serial.set()
                            raise CommunicationError
                        else:
                            # recurse to query again
                            time.sleep(5)

                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('SERIAL Not available xisted card:')
                            event_serial.set()
                            self.serial_cntr += 1
                            self.query(str(string_qr))


                except Exception as ex_qr:
                    app.kernel().app.logger.warning('OCC error SERIAL query:' + str(ex_qr))
                    event_serial.set()
                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('SERIAL Not available xisted card:')
                    raise CommunicationError

                try:
                    self.card.close()
                except:
                    app.kernel().app.logger.warning('SERIAL Not available xisted card:')
                    event_serial.set()
                event_serial.set()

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
                try:
                    self.event_tcp.wait()
                    self.event_tcp.clear()

                    self.read_str = str(self.card.query(str(string_qr)))
                except Exception as ex_wr:
                    app.kernel().app.logger.warning('TCP/IP resource qr error:' + str(ex_wr))
                    self.event_tcp.set()
                    raise CommunicationError

                self.event_tcp.set()

            return self.read_str

        def agilent_binary(self):
            #TODO lock the adapter

            #TODO event_usb_gpib.wait()
            #TODO event_usb_gpib.clear()
            lock_usb_gpib.acquire()
            print('BINARY with usb gpib on add lock:' + str(self.addressing) + ';status:' + str(event_usb_gpib))
            peel_proc = peel(ResourceManager.usb_card_port)

            card_addr = peel_proc.serial_addr_peel()
            card = serial.Serial(card_addr)

            card.timeout = 100000

            wr_termination = '\n'

            try:

                card.write(bytes((str(self.addressing) + wr_termination).encode()))
                card.write(bytes(('++auto 0' + wr_termination).encode()))
                card.write(bytes(('++read_tmo_ms 3000' + wr_termination).encode()))
                card.write(bytes(('FORM:DATA REAL,32' + wr_termination).encode()))  # only for trace request

                print('QRY start')
                qr_begin = time.time()

                card.write(bytes((':TRAC:DATA? TRACE1' + wr_termination).encode()))
                card.write(bytes(('++read eoi' + wr_termination).encode()))

                # resp = bytearray(card.readline())

                # default variables
                header_hash = card.read(1)
                header_digit = card.read(1)
                print('HEADER bytes:' + str(int(header_digit)))
                data_bytes = card.read(int(header_digit))
                print('DATA bytes:' + str(data_bytes))
                resp = bytearray(card.read(int(data_bytes)))

                ascii_resp = []

                i = 0
                # for i in range(start_i, len(resp)-2, 4):
                while i < len(resp) - 1:
                    # rint('CURR start_i:'+str(i))
                    ascii_resp.append(str((struct.unpack('>f', bytes(resp[i:i + 4]))[0])))
                    i += 4


                if len(ascii_resp)<80 and self.agilent_cntr > int(3):
                    time.sleep(15)
                    self.agilent_cntr = +1
                    #TODO event_usb_gpib.set()
                    lock_usb_gpib.release()
                    self.agilent_binary()

            except Exception as ex:
                app.kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex))
                # lock2.release()

                if self.agilent_cntr > int(3):
                    try:
                        card.close()
                    except:
                        app.kernel().app.logger.warning('Agilent no card')
                        #TODO event_usb_gpib.set()
                        lock_usb_gpib.release()

                    raise CommunicationError
                else:
                    time.sleep(5)
                    self.agilent_cntr = +1
                    #TODO event_usb_gpib.set()
                    lock_usb_gpib.release()
                    self.agilent_binary()

                # print('finish 2 board query:'+str(self.read_str))

            #TODO event_usb_gpib.set()
            lock_usb_gpib.release()
            print('BINARY with usb gpib on release:' + str(self.addressing) + ';status:' + str(event_usb_gpib))

            card.close()

            try:
                self.result = str(','.join(ascii_resp))
            except UnboundLocalError:
                raise CommunicationError

            return self.result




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

            # self.tcp_lock.acquire() #lock to current instance

            card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            card.settimeout(self.timeout)

            card.connect((self.ip_addr, int(self.ip_port)))

            card.close()

            # self.tcp_lock.release()

            return 0

        def write_tcp(self, string_wr):

            # self.tcp_lock.acquire()  # lock to current instance

            try:
                self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                self.card.connect((self.ip_addr, int(self.ip_port)))
                self.card.settimeout(self.timeout)

                self.card.sendall(bytes(string_wr.encode()))

                self.card.sendall(bytes(self.write_termination.encode()))

            except Exception as ex_qr:
                app.kernel().app.logger.warning('OCC error TCP/IP write:' + str(ex_qr))
                self.card.close()
                self.tcp_lock.release()
                raise

            self.card.close()

            # time.sleep(0.01)

            # self.tcp_lock.release()

            return 0

        def query_tcp(self, string_qr):
            # self.tcp_lock.acquire()

            try:

                self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                # print('Curr card:'+str(self.card))
                # time.sleep(0.01)

                time.sleep(0.1)  # artifical delay
                # TODO fix connection refuse, probably if we open from more than 1 place
                self.card.connect((self.ip_addr, int(self.ip_port)))
                # print('curr tmo:'+str(self.timeout))
                self.card.settimeout(self.timeout)
                '''
                try:
                    self.card.connect((self.ip_addr, int(self.ip_port)))
                except ConnectionRefusedError:
                    current_kernel.app.logger.warning('Occ conn refused err')
                '''
                self.card.send(string_qr.encode())

                # print('message:'+str(string_qr))
                self.card.send(self.write_termination.encode())
                # time.sleep(0.01)
                list_result = []
                i_tmo = 0
                read_in_str = ''
                while (i_tmo < 1000):

                    # print(termination_char)
                    time.sleep(0.0001)
                    data = self.card.recv(1000)
                    # s.close()

                    # print("".join(fragments))

                    # print("received data:", data)
                    stringdata = data.decode('utf-8')

                    list_result.append(stringdata)

                    # if list_result contain tarmination break
                    if self.read_termination.encode() in data:
                        read_in_str = str(''.join(list_result)).strip(self.read_termination)
                        # print('final evaluation:' + str(read_in_str))
                        # print('SWE FINISH/////////////:' + str(i_tmo))
                        break

                    i_tmo += 1

                # self.card.close()


            except Exception as ex_qr:
                app.kernel().app.logger.warning('OCC error TCP/IP query:' + str(ex_qr))
                self.card.close()
                # self.tcp_lock.release()
                raise
            # print('/////////////:' + str(read_in_str.strip(str(self.read_termination))))
            self.read_str = read_in_str.strip(';\r')  # (''.join(list_result))

            self.card.close()
            # self.tcp_lock.release()

            return self.read_str



        def wait_for_srq(self):
            # TODO this function observe the SRQ of the didecated instrument, and waiting till an event
            # TODO similar to "query"
            if self.board_type == 'gpib':
                if int(self.board_no) == 10:

                    time.sleep(0.1)
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock2.acquire()
                    event2.wait()
                    event2.clear()
                    time.sleep(0.1)

                    # print('ACQUIRE gpib 2 in QUERY:' + str(lock2))
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = 30
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # TODO cyclic here

                        self.req_resolution = 0.5
                        srq_i = 0
                        while (srq_i < self.srq_tmo):

                            self.card.write('++srq')

                            self.srq_read = str(self.card.read())

                            # print('curr srq in hp:'+str(self.srq_read))

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution

                        # print('res from read:'+str(self.read_str))

                        # time.sleep(0.5)
                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        # lock2.release()
                        '''

                        if self.eth_gpib1_cntr_srq>int(10):
                            try:
                                self.card.close()
                            except:
                                app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                            event2.set()
                            raise CommunicationError
                        else:
                            time.sleep(2)
                            self.eth_gpib1_cntr_srq=+1
                            self.wait_for_srq()
                        '''
                        time.sleep(self.srq_tmo / 2)
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                        event2.set()
                        # raise CommunicationError
                    event2.set()
                    # print('RELEASE gpib 2 in QUERY:' + str(lock2))

                if int(self.board_no) == 20:
                    #print('3 board srq request')
                    # for HP urh!!!!!!!!!!!!!!!!!!!!!!!!!

                    lock3.acquire()
                    try:
                        # put here the resource opening
                        self.card = self.rm.open_resource(str(ResourceManager.usb_card_port)+'::INSTR', write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                        # self.card.write('++auto 0')
                        # self.card.write(string_qr)
                        # self.card.write('++auto 1')
                        #print('curr addr:' + str(self.addressing))

                        time.sleep(0.2)

                        # print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read = 0

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            #print('read out srq state:' + str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            # time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution


                    except Exception as ex_qr:

                        app.kernel().app.logger.warning('OCC err gpib usb query:' + str(ex_qr))
                        raise CommunicationError

                    lock3.release()

                if int(self.board_no) == 11:
                    # print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock1.acquire()
                    event1.wait()
                    event1.clear()
                    try:
                        # self.card.write('++mode 1')

                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        #print('number 2 card tmo:' + str(self.timeout))

                        self.card.timeout = self.timeout

                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                        # self.card.write('++auto 0')
                        # self.card.write(string_qr)
                        # self.card.write('++auto 1')
                        #print('curr addr:' + str(self.addressing))

                        time.sleep(0.2)

                        # print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read = 0

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            #print('read out srq state:' + str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            # time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution

                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        # lock1.release()

                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                            event1.set()
                            raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                    # lock1.release()
                    event1.set()

        def wait_for_srq(self):
            # TODO this function observe the SRQ of the didecated instrument, and waiting till an event
            # TODO similar to "query"
            if self.board_type == 'gpib':
                if int(self.board_no) == 10:

                    time.sleep(0.1)
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock2.acquire()
                    event2.wait()
                    event2.clear()
                    time.sleep(0.1)

                    # print('ACQUIRE gpib 2 in QUERY:' + str(lock2))
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout
                        self.srq_tmo = 1000  # in sec
                        self.srq_stat = False

                        # TODO cyclic here

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):

                            self.card.write('++srq')

                            self.srq_read = str(self.card.read())

                            if self.srq_read == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution

                        # print('res from read:'+str(self.read_str))

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        # lock2.release()

                        # print('finish 2 board query:'+str(self.read_str))
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                        # lock2.release()
                        event2.set()
                        # print('RELEASE gpib 2 in QUERY:' + str(lock2))

                if int(self.board_no) == 20:
                    #print('3 board srq request')
                    # for HP urh!!!!!!!!!!!!!!!!!!!!!!!!!

                    event_usb_gpib.wait()
                    event_usb_gpib.clear()
                    try:
                        # put here the resource opening
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port, write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                        # self.card.write('++auto 0')
                        # self.card.write(string_qr)
                        # self.card.write('++auto 1')
                        #print('curr addr:' + str(self.addressing))

                        time.sleep(0.2)

                        # print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read = 0

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            #print('read out srq state:' + str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            # time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution


                    except Exception as ex_qr:

                        app.kernel().app.logger.warning('OCC err gpib usb query:' + str(ex_qr))
                        event_usb_gpib.set()
                        raise CommunicationError

                    event_usb_gpib.set()

                if int(self.board_no) == 11:
                    # print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    # lock1.acquire()
                    event1.wait()
                    event1.clear()
                    try:
                        # self.card.write('++mode 1')

                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        #print('number 2 card tmo:' + str(self.timeout))

                        self.card.timeout = self.timeout

                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                        # self.card.write('++auto 0')
                        # self.card.write(string_qr)
                        # self.card.write('++auto 1')
                        #print('curr addr:' + str(self.addressing))

                        time.sleep(0.2)

                        # print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read = 0

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            #print('read out srq state:' + str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            # time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution

                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        # lock1.release()

                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                            event1.set()
                            raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                    # lock1.release()
                    event1.set()


        def wait_for_srq(self):
            #TODO this function observe the SRQ of the didecated instrument, and waiting till an event
            #TODO similar to "query"
            if self.board_type == 'gpib':
                if int(self.board_no) == 10:

                    time.sleep(0.1)
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!
                    #lock2.acquire()
                    event2.wait()
                    event2.clear()
                    time.sleep(0.1)

                    #print('ACQUIRE gpib 2 in QUERY:' + str(lock2))
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout
                        self.srq_tmo=1000 #in sec
                        self.srq_stat=False


                        #TODO cyclic here

                        self.req_resolution=0.1
                        srq_i=0
                        while(srq_i<self.srq_tmo):

                            self.card.write('++srq')

                            self.srq_read = str(self.card.read())

                            if self.srq_read==1:
                                #1--> srq asserted "low level"
                                #0--> srq not asserted "high level"
                                self.srq_stat=True
                                break


                            time.sleep(self.req_resolution)
                            srq_i+=self.req_resolution


                        #print('res from read:'+str(self.read_str))


                        time.sleep(0.5)
                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        #lock2.release()


                        #print('finish 2 board query:'+str(self.read_str))
                        try:
                            self.card.close()
                        except:
                            app.kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                        #lock2.release()
                        event2.set()
                        #print('RELEASE gpib 2 in QUERY:' + str(lock2))

                if int(self.board_no) == 20:
                    #print('3 board srq request')
                    # for HP urh!!!!!!!!!!!!!!!!!!!!!!!!!

                    event_usb_gpib.wait()
                    event_usb_gpib.clear()
                    try:
                        # put here the resource opening
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port, write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        #self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))



                        #self.card.write('++auto 0')
                        #self.card.write(string_qr)
                        #self.card.write('++auto 1')
                        print('curr addr:' + str(self.addressing))


                        time.sleep(0.2)

                        #print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read=0


                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            print('read out srq state:'+str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            #time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''


                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution


                    except Exception as ex_qr:

                        app.kernel().app.logger.warning('OCC err gpib usb query:' + str(ex_qr))
                        event_usb_gpib.set()
                        raise CommunicationError


                    event_usb_gpib.set()

                if int(self.board_no) == 11:
                    #print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    #lock1.acquire()
                    event1.wait()
                    event1.clear()
                    try:
                        # self.card.write('++mode 1')

                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        #print('number 2 card tmo:' + str(self.timeout))

                        self.card.timeout=self.timeout

                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

                        # self.card.write('++auto 0')
                        # self.card.write(string_qr)
                        # self.card.write('++auto 1')
                        #print('curr addr:' + str(self.addressing))

                        time.sleep(0.2)

                        # print('currently addressed spoll:' + str(self.card.query('++spoll')))

                        time.sleep(0.2)
                        self.srq_read = 0

                        self.req_resolution = 0.1
                        srq_i = 0
                        while (srq_i < self.srq_tmo):
                            '''
                            self.card.write('++addr 20')

                            #time.sleep(2)
                            self.card.write('++spoll 20')
                            #time.sleep(2)
                            '''
                            self.srq_read = str(self.card.query('++srq'))
                            #print('read out srq state:' + str(self.srq_read))
                            '''
                            self.card.write('++auto 0')
                            self.card.write('*ESR?')
                            self.card.write('++auto 1')
                            self.card.write('++read 10')
                            self.esr_read = str(self.card.read())
                            print('event state:' + str(self.esr_read))
                            '''
                            # time.sleep(0.5)

                            '''
                            self.stb_read = str(self.card.query('++status'))
                            print('curr stb:'+str(self.stb_read))
                            #time.sleep(2)
                            '''

                            if int(self.srq_read) == 1:
                                # 1--> srq asserted "low level"
                                # 0--> srq not asserted "high level"
                                self.srq_stat = True
                                break

                            time.sleep(self.req_resolution)
                            srq_i += self.req_resolution

                    except Exception as ex_qr:
                        app.kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        #lock1.release()


                        try:
                                self.card.close()
                        except:
                                app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                                event1.set()
                                raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        app.kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                    #lock1.release()
                    event1.set()

            #return self.srq_stat



            '''
            if (self.gpib_d == ('GPIB2')):
                #print('2 board srq')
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
                    #print('act srq:' + str(srq))
                    time.sleep(0.01)

                lock1.release()


            else:
                print('there is no available srq')
                print('available only on ni backend')
            '''

        def write_with_check(self, message):
            # this function required, it checks the tcp socket
            #print('state check')
            # if occur some error it call the original function again
            # cycling number is 3


            self.i_check=0
            self.com_fault=False
            while self.i_check<5:

                try:
                    self.visa_status=self.card.write(str(message))
                except:
                    self.visa_status=None
                    self.com_fault=True


                if self.visa_status[1] == constants_visa.StatusCode.success:
                    status = 1
                    break
                elif self.i_check==5 and (self.visa_status[1] == constants_visa.StatusCode.error or self.com_fault==True):
                    # todo call the funct again
                    status=-1
                    raise CommunicationError
                else:
                    status = -1
                time.sleep(10)
                self.i_check+=1

            return status


#ResourceManager.open_resource.query_spec(1,1)