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
import fmeter
import struct
import socket
from visa import constants as constants_visa
from fmeter.common import AddressPeel as peel
# from threading import Thread
# from threading import Lock

from threading import BoundedSemaphore

#eth_gpib_effort_test.prologix_ver_req()



from fmeter.exceptions import CommunicationError, OpenError

#TODO temporary set Lock, locks does not influence
'''
lock_gpib_eth_1 =Lock()
lock_gpib_eth_2 = Lock()
lock_pci_gpib = Lock()
lock_tcp = Lock()
lock_serial = Lock()
lock_serial_1 =Lock()
lock_serial_2 = Lock()
lock_usb_gpib1 = Lock()
lock_usb_gpib2 = Lock()
'''


lock_gpib_eth_1 = BoundedSemaphore()
lock_gpib_eth_2 = BoundedSemaphore()
lock_pci_gpib = BoundedSemaphore()
lock_tcp = BoundedSemaphore()
lock_serial = BoundedSemaphore()
lock_serial_1 = BoundedSemaphore()
lock_serial_2 = BoundedSemaphore()
lock_usb_gpib1 = BoundedSemaphore()
lock_usb_gpib2 = BoundedSemaphore()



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

    '''
    event3.wait()
    event3.clear()
    '''
    lock_pci_gpib.acquire()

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
    finally:
        #event3.set()
        lock_pci_gpib.release()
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
def test_resource_manager(current_ip_addr, comm_parameters: str=None):
    # print('CURR inst addr to test:' + str(current_ip_addr))
    # print('CURR resource manager:'+str(app_kernel.config['RESOURCE_MANAGER']))
    if fmeter.get_kernel().app.config['RESOURCE_MANAGER'] == 'eth_gpib':
        # if resource_manager == 'eth_gpib':
        return ResourceManager.test_instrument(current_ip_addr, comm_parameters=comm_parameters)
    else:
        return 2  # == 'VISA'


class ResourceManager(Thread):
    backend_for_phy = backend = None
    first_card_addr = None
    first_card_port = None
    second_card_addr = None

    second_card_port = None
    usb_card_port1=None
    usb_card_port2 = None

    # print('lock_gpib_eth_2 stat res:' + str(lock_gpib_eth_2))

    def __init__(self, backend):
        self.backend = ResourceManager.backend_for_phy = backend
        Thread.__init__(self)
        rm = visa.ResourceManager(self.backend)

    def list_resources(self):
        rm = visa.ResourceManager(self.backend)
        list_res = rm.list_resources()
        return list_res

    def gpib_virtual_pipe(self, first_card_addr, first_card_port, second_card_addr, second_card_port, usb_card_port1, usb_card_port2):
        print('gyanús ez a dolog nekem: ', first_card_addr, first_card_port, second_card_addr, second_card_port, usb_card_port1, usb_card_port2)
        ResourceManager.first_card_addr = first_card_addr
        ResourceManager.first_card_port = first_card_port
        ResourceManager.second_card_addr = second_card_addr
        ResourceManager.second_card_port = second_card_port
        ResourceManager.usb_card_port1 = usb_card_port1
        ResourceManager.usb_card_port2 = usb_card_port2

    @staticmethod
    def prologix_inst_stat_first(gpib_addr, resource_ip_addr, resource_port):
        #TODO refactor!!!!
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

            #print('result rd string:' + str(read_in_str))
            status_byte = int(read_in_str)
            #print('status bytes in second:' + str(status_byte) + 'GPIB addr:' + str(gpib_addr))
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
            fmeter.get_kernel().app.logger.warning("TCPIP error occured on address:" + str(addr_to_check))
            status = -1

        return status

    @staticmethod
    def test_instrument(addr_to_check, comm_parameters):
        # ONLY for VISA compatible instrumet testing
        print('test ip inst with addr:' + str(addr_to_check))

        visa_type_addr=addr_to_check
        peel_proc = peel(addr_to_check)
        board_type = peel_proc.get_board_type()
        if board_type == 'tcpip':
            addr_to_check = peel_proc.addr_peel()
            status = ResourceManager.test(addr_to_check)

        if board_type == 'gpib':
            #TODO fix the blocking effect!!!!!!

            rm = visa.ResourceManager(ResourceManager.backend_for_phy)
            gpib_addr_to_check = peel_proc.addr_peel()
            board_no = peel_proc.get_board_no()

            if int(board_no) == 10:
                lock_gpib_eth_2.acquire()
                try:
                    '''

                    status = ResourceManager.prologix_inst_stat_first(gpib_addr_to_check,
                                                                      ResourceManager.first_card_addr,
                                                                   ResourceManager.first_card_port)
                    '''
                    status=1
                except Exception as ex:
                    print('EXCEption in gpib eth state req:' + str(ex))
                    status = -1

                finally:
                    lock_gpib_eth_2.release()


            if int(board_no) == 11:
                gpib_addr_to_check = peel_proc.addr_peel()
                lock_gpib_eth_1.acquire()

                try:
                    '''
                    status = ResourceManager.prologix_inst_stat_second(gpib_addr_to_check,
                                                                       ResourceManager.second_card_addr,
                                                                    ResourceManager.second_card_port)
                    '''
                    status=1
                except Exception as ex:
                    print('EXCEption in gpib eth state req:' + str(ex))
                    status = -1

                finally:
                    lock_gpib_eth_1.release()


            if int(board_no) == 20:
                # TODO open the USB
                gpib_addr_to_check = peel_proc.addr_peel()

                lock_usb_gpib1.acquire()
                try:
                    card_resource = rm.open_resource(ResourceManager.usb_card_port1, write_termination='\r',
                                                     read_termination='\n')

                    status=1
                except Exception as ex:
                    # print('NO available resource:'+str(ex))
                    status = -1
                finally:
                    lock_usb_gpib1.release()
                
            if int(board_no) == 21:
                # TODO open the USB
                gpib_addr_to_check = peel_proc.addr_peel()

                lock_usb_gpib2.acquire()

                try:
                    card_resource = rm.open_resource(ResourceManager.usb_card_port2, write_termination='\r',
                                                     read_termination='\n')


                    status = 1

                except Exception as ex:
                    # print('NO available resource:'+str(ex))
                    status = -1

                finally:
                    lock_usb_gpib2.release()


            if (int(board_no) <= 9 and int(board_no) >= 0):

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
                    #TODO carry out for serial instruments, IN MEASURE class
                    addr_to_check = peel_proc.serial_addr_peel()
                    rm = visa.ResourceManager(ResourceManager.backend_for_phy)


                    lock_serial.acquire()
                    try:

                        qry_cmd = (serial_param_fraction_and_set(comm_parameters))
                        print('QRY cmd:'+str(qry_cmd))
                        
                        if qry_cmd[5]==None:

                            #TODO request serial status
                            check_ser=serial.Serial(addr_to_check)
                            #print('check_ser:'+str(check_ser.getCTS()))
                            #probably address is enough to obtaiin the proper state
                            card = serial.Serial(str(addr_to_check), rtscts=1)
                            #card.bytesize = serial.SEVENBITS
                            #card.parity = serial.PARITY_ODD
                            cts_pin=card.getCTS() #OK if instr present it is true
                            #cd_pin = card.getCD()
                            #dsr_pin = card.getDSR()
                            #ri_pin = card.getRI()

                            print('curr cts stat:' + str(cts_pin)+';'+str(addr_to_check))
                            #print('curr cd stat:' + str(cd_pin) + ';' + str(addr_to_check))
                            #print('curr dsr stat:' + str(dsr_pin) + ';' + str(addr_to_check))
                            #print('curr ri stat:' + str(ri_pin) + ';' + str(addr_to_check))


                            if bool(cts_pin)==True:
                                status=1
                            else:
                                status=-1
                        else:
                            # TODO request useing special attributes for cmd request, setting baud rate etc...
                            #open resource, then qry the specified command
                            print('REQ spec cmd in serial')
                            #setting up comm channel

                            try:
                                baud_rate = int(qry_cmd[0])
                            except:
                                baud_rate = 9600
                            try:
                                parity_value = qry_cmd[1]
                            except:
                                parity_value = "None"
                            try:
                                data_bits = int(qry_cmd[2])
                            except:
                                data_bits = 8



                            print('SER addr:'+str(visa_type_addr))
                            instance = rm.open_resource(visa_type_addr,read_termination='\r\n',
                                                                                write_termination='\r\n') #TODO fixme


                            # basic config for communication
                            print('SER addr begin to set:' + str(visa_type_addr))
                            instance.baud_rate = baud_rate
                            instance.data_bits = data_bits
                            instance.timeout = 2000

                            print('begin to set parity')
                            # parity setting
                            # it can be "even" "odd" "none"

                            if parity_value == "ODD":
                                instance.parity = constants_visa.Parity.odd

                            if parity_value == "None":
                                instance.parity = constants_visa.Parity.none

                            if parity_value == "EVEN":
                                instance.parity = constants_visa.Parity.even


                            '''
                            instance.baud_rate = 9600
                            instance.data_bits = 8
                            instance.timeout = 20000

                            instance.parity = constants_visa.Parity.none
                            '''

                            try:
                                print('qry with spec cmd:'+str(qry_cmd[5]))
                                spec_stat_resp = instance.query(str(qry_cmd[5]))
                                print('resp from instr:'+str(spec_stat_resp))
                                status = 1
                            except Exception as ex:
                                print('PRoblem occured during spec instr req:'+str(ex))
                                status=-1

                            
                        
                        #status=1
                    except:
                        status=-1
                        #event_serial.set()
                    finally:
                        #event_serial.set()
                        lock_serial.release()    

                    #status=1 #TODO fixme


        return status


    class open_resource():
        #default communication settings
        data_bits = 8
        baud_rate = 9600
        parity = constants_visa.Parity.odd
        read_termination = None
        write_termination = None
        timeout = 100000 #set in ms
        card=None
        # read_str=None



        '''
        eth_gpib1_cntr = 0
        eth_gpib2_cntr = 0
        agilent_cntr=0
        eth_gpib_usb_cntr = 0
        eth_gpib1_cntr_srq = 0  
        
        '''
        use_eoi=None
        pci_gpib_cntr = 0
        serial_cntr = 0

        def __init__(self, addr, read_termination: str='\n', write_termination: str='\n', stat_cmd: str=None, use_eoi: bool=True):

            print('erőforrás megnyitva: ', addr)

            #TODO stat_cmd for spec instrument request
            # print('curr eth gpib addr:'+str(addr))

            self.rm = visa.ResourceManager(ResourceManager.backend_for_phy)
            peel_proc = peel(addr)
            self.board_type = peel_proc.get_board_type()
            self.read_termination = read_termination
            self.write_termination = write_termination
            self.use_eoi=use_eoi
            self.addr = addr

            self.tcp_lock = threading.Lock()
            self.write_lock = threading.Lock()
            '''
            self.eth_gpib1_cntr = 0
            self.eth_gpib2_cntr = 0
            self.agilent_cntr = 0

            self.eth_gpib_usb_cntr = 0

            self.eth_gpib1_cntr_srq = 0
            
            
            '''
            self.pci_gpib_cntr = 0
            self.serial_cntr = 0

            if self.board_type == 'gpib':
                print('GPIB')
                self.board_no = peel_proc.get_board_no()

                if int(self.board_no) == 10:
                    print('BOARDNUM10')

                    lock_gpib_eth_2.acquire()
                    # print('ACQUIRE gpib 2 in OPEN RES:' + str(lock_gpib_eth_2))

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

                    except Exception as ex:
                        print('last status:' + str(self.rm.visalib.last_status))
                        fmeter.get_kernel().app.logger.warning('ETH GPIB HP open resource exception occured:' + str(ex))
                        raise OpenError

                    finally:
                        self.card.close()
                        lock_gpib_eth_2.release()

                if int(self.board_no) == 11:
                    print('BOARDNUM11')

                    self.ip_addr = ResourceManager.second_card_addr
                    self.ip_port = ResourceManager.second_card_port

                    lock_gpib_eth_1.acquire()

                    try:

                        self.card = self.rm.open_resource(
                            'TCPIP::' + str(ResourceManager.second_card_addr) + '::' + str(
                                ResourceManager.second_card_port) + '::SOCKET', write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = 300000

                        addr_peeled = peel_proc.addr_peel()

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)

                        time.sleep(0.5)
                    except Exception as ex:
                        #print('last status:' + str(self.rm.visalib.last_status))
                        fmeter.get_kernel().app.logger.warning('ETH GPIB FFT open resource exception occured:' + str(ex))
                        # lock_gpib_eth_1.release()

                        raise OpenError
                    finally:
                        self.card.close()
                        lock_gpib_eth_1.release()

                if int(self.board_no) == 20:
                    print('BOARDNUM20')
                    # for URH ws, prologix usb-gpib

                    lock_usb_gpib1.acquire()
                    #print('OPEN with usb gpib on add lock:;status:' + str(lock_usb_gpib1))
                    #TODO select the specified operation mode

                    try:
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port1, write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout

                        addr_peeled = peel_proc.addr_peel()

                        # self.open_resource_tcp()
                        '''
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')
                        # TODO select the specified operation mode
                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')
                        '''
                        self.gpib_set_read_termination()
                        self.gpib_set_write_termination()


                        self.write_with_check('++read_tmo_ms 3000')

                        self.addressing = '++addr ' + str(addr_peeled)

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)
                    except Exception as ex:
                        #print('last status:' + str(self.rm.visalib.last_status))
                        fmeter.get_kernel().app.logger.warning('USB GPIB open resource exception occured:' + str(ex))

                        #lock_usb_gpib1.release()
                        raise OpenError

                    finally:
                        self.card.close()
                        lock_usb_gpib1.release()
                        print('exit from GPIBusb1')

                if int(self.board_no) == 21:
                    print('BOARDNUM21')
                    # for URH ws, prologix usb-gpib

                    lock_usb_gpib2.acquire()
                    #print('OPEN with usb gpib on add lock:;status:' + str(lock_usb_gpib1))
                    # TODO select the specified operation mode


                    # TODO: eddig nincs antenna selector hiba
                    print('KUTYAELÁSVA? ', ResourceManager.usb_card_port2)

                    try:
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port2, write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout

                        addr_peeled = peel_proc.addr_peel()
                        print('addrpeeled: ', addr_peeled)


                        '''
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        # TODO select the specified operation mode
                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')
                        '''

                        # TODO: itt jön elosszor előa hiba!!!!!!!!!!!!!!!!!!!!!!
                        self.gpib_set_read_termination()
                        print('uhuhu')
                        self.gpib_set_write_termination()
                        print('hheba')

                        self.write_with_check('++read_tmo_ms 3000')


                        # TODO not need addr when you open the resource
                        self.addressing = '++addr ' + str(addr_peeled)

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)
                    except Exception as ex:
                        print('last status:' + str(self.rm.visalib.last_status))
                        print('VMI HIBA: ', ex)
                        fmeter.get_kernel().app.logger.warning('USB GPIB open resource exception occured:' + str(ex))
                        raise OpenError

                    finally:
                        self.card.close()
                        lock_usb_gpib2.release()
                        print('exit from GPIBusb2')



                # if int(self.board_no) == 20:
                #     # URH workstation - USB GPIB 1
                #     lock_usb_gpib1.acquire()
                #
                #     try:
                #         self.card = self.rm.open_resource(
                #             ResourceManager.usb_card_port1,
                #             write_termination='\r',
                #             read_termination='\n'
                #         )
                #
                #         self.card.timeout = self.timeout
                #
                #         addr_peeled = peel_proc.addr_peel()
                #
                #         # --- Prologix / USB-GPIB init ---
                #         self.write_with_check('++mode 1')  # controller mode
                #         self.write_with_check('++auto 0')  # manual control recommended
                #         self.write_with_check('++eot_enable 1')
                #         self.write_with_check('++eot_char 10')
                #         self.write_with_check('++eos 3')
                #         self.write_with_check('++eoi 1')
                #         self.write_with_check('++read_tmo_ms 3000')
                #
                #         # instrument address
                #         self.addressing = f'++addr {addr_peeled}'
                #         self.write_with_check(self.addressing)
                #
                #         # IMPORTANT: DO NOT CLOSE HERE
                #
                #     except Exception as ex:
                #         fmeter.get_kernel().app.logger.warning(
                #             'USB GPIB (port1) open resource exception: ' + str(ex)
                #         )
                #         raise OpenError
                #
                #     finally:
                #         lock_usb_gpib1.release()
                #         print('USB-GPIB1 initialized')
                #
                # if int(self.board_no) == 21:
                #     print(f"USB-GPIB2 nyitás: {ResourceManager.usb_card_port2}")
                #     print(f"Elérhető erőforrások: {self.rm.list_resources()}")
                #
                #     lock_usb_gpib2.acquire()
                #     try:
                #         # Ellenőrizd, hogy a port elérhető-e
                #         import os
                #         if not os.path.exists(ResourceManager.usb_card_port2):
                #             print(f"PORT NEM LÉTEZIK: {ResourceManager.usb_card_port2}")
                #             # Próbáld ki a másik portot
                #             ResourceManager.usb_card_port2 = '/dev/ttyUSB0'
                #
                #         # Ne zárd be a finally-ban!
                #         self.card = self.rm.open_resource(
                #             ResourceManager.usb_card_port2,
                #             write_termination='\r',
                #             read_termination='\n'
                #         )
                #         self.card.timeout = self.timeout
                #         print(f"Kapcsolat sikeresen megnyitva: {self.card}")
                #
                #     except Exception as ex:
                #         print(f"HIBA: {ex}")
                #         print(f"Port: {ResourceManager.usb_card_port2}")
                #         print(f"Elérhető resource-ok: {self.rm.list_resources()}")
                #         raise OpenError
                #     finally:
                #         lock_usb_gpib2.release()

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    print('boardnum: ', self.board_no)
                    #TODO make instance per board, now only valid for 1 board
                    lock_pci_gpib.acquire()

                    try:
                        # pyvisa allow to open instr when the inst is not present
                        self.card = self.rm.open_resource(str(self.addr))
                        self.card.timeout = self.timeout  # set tmo in ms

                    except Exception as ex:

                        fmeter.get_kernel().app.logger.warning('PCI GPIB open resource exception occured:' + str(ex))
                        raise OpenError

                    finally:
                        self.card.close()
                        lock_pci_gpib.release()

            if self.board_type == 'serial':
                print('SERIAL')
                #TODO make instance per ser addr, now only valid for 1 addr

                lock_serial.acquire()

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

                    fmeter.get_kernel().app.logger.warning('SERIAL open resource exception occured:' + str(ex))
                    raise OpenError

                finally:
                    self.card.close()
                    lock_serial.release()


            if self.board_type == 'tcpip':
                print('TCPIP')
                self.ip_addr = peel_proc.addr_peel()
                self.ip_port = peel_proc.get_ip_port()

                try:
                    self.card = self.rm.open_resource(str(self.addr), read_termination=self.read_termination,
                                                      write_termination=self.write_termination)
                    self.card.timeout = self.timeout
                except Exception as ex:
                    fmeter.get_kernel().app.logger.warning('TCP/IP open resource exception occured:' + str(ex))
                    # self.card=ex
                    raise OpenError

        def write(self, string_wr):
            peel_proc = peel(self.addr)

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:
                    # for hp!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    lock_gpib_eth_2.acquire()

                    try:
                        # TODO fix term chart "eos" settings, get from upper layers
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


                    except Exception as ex_wr:
                        fmeter.get_kernel().app.logger.warning('NO OPEN ETH GPIB HP resource:' + str(ex_wr))

                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_gpib_eth_2.release()
                        #event2.set()


                if int(self.board_no) == 11:
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                    lock_gpib_eth_1.acquire()
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.second_card_addr + '::' + ResourceManager.second_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout
                        #print('number 2 card tmo wrt:' + str(self.timeout))

                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')

                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')

                        # print('open res gpib 11 addr:'+str(self.addressing))
                        self.write_with_check(self.addressing)

                        # self.card.write('++auto 0')

                        wr_status = self.write_with_check(string_wr)

                    except Exception as ex_wr:

                        fmeter.get_kernel().app.logger.warning('NO OPEN ETH GPIB FFT resource:' + str(ex_wr))
                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_gpib_eth_1.release()

                if int(self.board_no) == 20:
                    # for URH ws, usb-gpib

                    #print('WAIT in write usb gpib:' + str(self.addressing) + ';status:'+str(lock_usb_gpib1))
                    lock_usb_gpib1.acquire()
                    #print('WRITE ACQUIRE ---- with usb gpib on add lock:'+str(self.addressing)+';status:'+str(lock_usb_gpib1))


                    try:
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port1, write_termination='\r',
                                                          read_termination='\n')

                        #print('try to write agilent on:' + str(ResourceManager.usb_card_port2))

                        self.card.timeout = self.timeout
                        #print('number 2 card tmo wrt:' + str(self.timeout))
                        '''
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')
                        # TODO select the specified operation mode
                        self.write_with_check('++eos 2') #original 3
                        self.write_with_check('++eoi 1')
                        '''
                        self.gpib_set_read_termination()
                        self.gpib_set_write_termination()
                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')


                        self.write_with_check(self.addressing)

                        #redundant addressing
                        time.sleep(0.05)
                        self.write_with_check(self.addressing)

                        # self.card.write('++auto 0')
                        wr_status = self.write_with_check(string_wr)

                    except Exception as ex_wr:
                        fmeter.get_kernel().app.logger.warning('NO OPEN USB GPIB resource:' + str(ex_wr))
                        raise CommunicationError

                    finally:
                        lock_usb_gpib1.release()
                        self.card.close()
                    #print('WRITE RELEASE ---- with usb gpib on add release:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
                
                if int(self.board_no) == 21:
                    # for URH ws, usb-gpib

                    #print('WAIT in write usb gpib:' + str(self.addressing) + ';status:'+str(lock_usb_gpib1))
                    lock_usb_gpib2.acquire()
                    #print('WRITE ACQUIRE ---- with usb gpib on add lock:'+str(self.addressing)+';status:'+str(lock_usb_gpib1))


                    try:
                        self.card = self.rm.open_resource(ResourceManager.usb_card_port2, write_termination='\r',
                                                          read_termination='\n')
                        #print('try to write miki on:'+str(ResourceManager.usb_card_port2))

                        self.card.timeout = self.timeout
                        #print('number 2 card tmo wrt:' + str(self.timeout))
                        '''
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')

                        # TODO select the specified operation mode
                        self.write_with_check('++eos 2') #original 3
                        self.write_with_check('++eoi 1')
                        '''
                        self.gpib_set_read_termination()
                        self.gpib_set_write_termination()
                        self.write_with_check('++read_tmo_ms 3000')

                        # self.card.write('++addr 8')
                        # self.card.write('++read 10')


                        self.write_with_check(self.addressing)

                        #redundant addressing
                        time.sleep(0.05)
                        self.write_with_check(self.addressing)

                        # self.card.write('++auto 0')

                        wr_status = self.write_with_check(string_wr)

                    except Exception as ex_wr:
                        fmeter.get_kernel().app.logger.warning('NO OPEN USB GPIB resource:' + str(ex_wr))
                        raise CommunicationError

                    finally:
                        lock_usb_gpib2.release()
                        self.card.close()

                    #print('WRITE RELEASE ---- with usb gpib on add release:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))



                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    # only valid for 1 board
                    wr_status = -1
                    # self.write_lock.acquire()
                    lock_pci_gpib.acquire()
                    try:

                        self.card = self.rm.open_resource(str(self.addr))
                        self.card.timeout = self.timeout  # set tmo in ms
                        gpib_status = self.card.write(str(string_wr))
                        # print('curr gpib stat:'+str(gpib_status[1]))
                        if gpib_status[1] == constants_visa.StatusCode.success:
                            wr_status = 1
                            lock_pci_gpib.release()
                        else:
                            if self.pci_gpib_cntr > int(1):
                                lock_pci_gpib.release()
                                raise CommunicationError
                            else:
                                # print('pci write again')
                                time.sleep(15)
                                lock_pci_gpib.release()
                                self.query(str(string_wr))
                                self.pci_gpib_cntr += 1

                    except Exception as ex_wr:

                        fmeter.get_kernel().app.logger.warning('GPIB PCI wr error:' + str(ex_wr) + ';' + str(string_wr))
                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_pci_gpib.release()


            if self.board_type == 'serial':
                # TODO redirect to pyserial


                lock_serial.acquire()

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
                    #event_serial.set()

                    fmeter.get_kernel().app.logger.warning('SERIAL wr error:' + str(ex_wr))
                    raise CommunicationError
                finally:
                    self.card.close()
                    lock_serial.release()

            if self.board_type == 'tcpip':
                try:
                    # todo excite maybe it contain some problem

                    self.card.write(str(string_wr))

                    wr_status = 1

                except Exception as ex_wr:
                    wr_status = -1
                    #self.event_tcp.set()
                    fmeter.get_kernel().app.logger.warning('TCP/IP resource wr error:' + str(ex_wr))
                    raise CommunicationError


            return 1

        def query(self, string_qr):

            if self.board_type == 'gpib':
                if int(self.board_no) == 10:
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!
                    lock_gpib_eth_2.acquire()

                    # print('ACQUIRE gpib 2 in QUERY:' + str(lock_gpib_eth_2))
                    try:
                        self.card = self.rm.open_resource(
                            'TCPIP::' + ResourceManager.first_card_addr + '::' + ResourceManager.first_card_port + '::SOCKET',
                            write_termination='\n',
                            read_termination='\n')

                        self.card.timeout = self.timeout

                        self.card.timeout = 30000

                        # turn off spoll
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

                        self.read_str = str(self.read_with_check())
                        #print('res from read in hp:' + str(self.read_str))

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        fmeter.get_kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        # lock_gpib_eth_2.release()
                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_gpib_eth_2.release()


                if int(self.board_no) == 20:
                    #print('qry function in usb:' + str(string_qr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                    #print('WAIT usb gpib IN QUERY:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
                    lock_usb_gpib1.acquire()

                    #print('QUERY ACQUIRE ---'+str(string_qr)+' usb gpib1 on add:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
                    try:

                        self.card = self.rm.open_resource(ResourceManager.usb_card_port1, write_termination='\r',
                                                          read_termination='\n')


                        self.card.timeout =100000# self.timeout

                        self.write_with_check(self.addressing)
                        '''
                        self.write_with_check('++mode 1')
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')
                        # TODO select the specified operation mode
                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')
                        '''
                        #self.write_with_check('++read_tmo_ms 3000')
                        self.gpib_set_read_termination()
                        self.gpib_set_write_termination()

                        self.write_with_check('++auto 0')
                        qr_begin=time.time()
                        self.write_with_check(str(string_qr))
                        #time.sleep(1)
                        #print('before read try to decode pck')
                        #self.write_with_check('++auto 1')
                        #self.read_str = self.card.read()
                        #time.sleep(10)
                        (self.write_with_check('++read eoi'))
                        self.read_str = str(self.read_with_check())

                        time.sleep(0.5)
                    except Exception as ex_qr:

                        #print('get into ex in usb gpib:' + str(ex_qr))

                        fmeter.get_kernel().app.logger.warning('ETH GPIB USB Not available xisted card:')
                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_usb_gpib1.release()
                    #print('QUERY release in usb1')


                if int(self.board_no) == 21:
                    #print('qry function in usb:' + str(string_qr))
                    # for HP!!!!!!!!!!!!!!!!!!!!!!!!!4

                    lock_usb_gpib2.acquire()

                    #print('QUERY ACQUIRE ---'+str(string_qr)+' usb gpib2 on add:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
                    try:

                        self.card = self.rm.open_resource(ResourceManager.usb_card_port2, write_termination='\r',
                                                          read_termination='\n')


                        self.card.timeout =100000# self.timeout

                        self.write_with_check(self.addressing)
                        self.write_with_check('++mode 1')

                        '''
                        self.write_with_check('++eot_enable 1')
                        self.write_with_check('++eot_char 10')
                        # TODO select the specified operation mode
                        self.write_with_check('++eos 3')
                        self.write_with_check('++eoi 1')
                        '''
                        self.gpib_set_read_termination()
                        self.gpib_set_write_termination()

                        # TODO not need addr when you open the resource

                        self.write_with_check('++auto 0')
                        qr_begin=time.time()
                        self.write_with_check(str(string_qr))
                        #time.sleep(1)
                        #print('before read try to decode pck')
                        #self.write_with_check('++auto 1')
                        #self.read_str = self.card.read()
                        #time.sleep(10)
                        (self.write_with_check('++read eoi'))
                        print('BEGIN QRY on gpib2')
                        self.read_str = str(self.read_with_check())
                        #self.read_str = str(self.card.read())
                        print('FINISH QRY on gpib2')

                        time.sleep(0.5)
                    except Exception as ex_qr:


                        fmeter.get_kernel().app.logger.warning('ETH GPIB USB Not available xisted card:')

                        raise CommunicationError

                    finally:

                        #TODO event_usb_gpib.set()
                        lock_usb_gpib2.release()
                        self.card.close()
                    #print('RELEASE usb2 gpib in query')

                if int(self.board_no) == 11:

                    lock_gpib_eth_1.acquire()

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
                        self.read_str = self.read_with_check()

                        time.sleep(0.5)
                    except Exception as ex_qr:
                        fmeter.get_kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))

                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_gpib_eth_1.release()

                if (int(self.board_no) <= 9 and int(self.board_no) >= 0):
                    # print('readout from pci instr;'+str(self.card))
                    #TODO only valid for 1 card
                    lock_pci_gpib.acquire()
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
                                    fmeter.get_kernel().app.logger.warning('PCI GPIB Not available xisted card:')
                                #event3.set()
                                lock_pci_gpib.release()
                                raise CommunicationError
                            else:
                                time.sleep(15)
                                #event3.set()
                                lock_pci_gpib.release()
                                self.query(str(string_qr))
                                self.pci_gpib_cntr += 1


                    except Exception as ex_qr:
                        fmeter.get_kernel().app.logger.warning('OCC error GPIB PCI query:' + str(ex_qr))
                        try:
                            self.card.close()
                        except:
                            fmeter.get_kernel().app.logger.warning('PCI GPIB Not available xisted card:')
                        #event3.set()
                        lock_pci_gpib.release()
                        raise CommunicationError

                    finally:
                        self.card.close()
                        lock_pci_gpib.release()

            if self.board_type == 'serial':


                lock_serial.acquire()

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
                                fmeter.get_kernel().app.logger.warning('SERIAL Not available xisted card:')
                            #event_serial.set()
                            lock_serial.release()
                            raise CommunicationError
                        else:
                            # recurse to query again
                            time.sleep(5)

                            try:
                                self.card.close()
                            except:
                                fmeter.get_kernel().app.logger.warning('SERIAL Not available xisted card:')
                            #event_serial.set()
                            #lock_serial.release()
                            self.serial_cntr += 1
                            self.query(str(string_qr))


                except Exception as ex_qr:
                    fmeter.get_kernel().app.logger.warning('OCC error SERIAL query:' + str(ex_qr))
                    raise CommunicationError

                finally:
                    self.card.close()

                    lock_serial.release()


            if self.board_type == 'tcpip':
                try:
                    self.read_str = str(self.card.query(str(string_qr)))
                except Exception as ex_wr:
                    fmeter.get_kernel().app.logger.warning('TCP/IP resource qr error:' + str(ex_wr))
                    #self.event_tcp.set()
                    raise CommunicationError

            return self.read_str

        def agilent_binary(self):

            #print('BINARY with usb gpib on WAIT:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))

            if int(self.board_no) == 20:
                lock_usb_gpib1.acquire()
                #print('BINARY ACQUIRE -----with usb gpib on add lock:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
                peel_proc = peel(ResourceManager.usb_card_port1)
    
                card_addr = peel_proc.serial_addr_peel()
                card = serial.Serial(card_addr)
            else:
                lock_usb_gpib2.acquire()
                #print('BINARY ACQUIRE -----with usb gpib on add lock:' + str(self.addressing) + ';status:' + str(lock_usb_gpib2))
                peel_proc = peel(ResourceManager.usb_card_port2)

                card_addr = peel_proc.serial_addr_peel()
                card = serial.Serial(card_addr)

            card.timeout = 100000

            wr_termination = '\n'

            try:

                card.write(bytes((str(self.addressing) + wr_termination).encode()))
                card.write(bytes(('++auto 0' + wr_termination).encode()))
                card.write(bytes(('++read_tmo_ms 3000' + wr_termination).encode()))
                card.write(bytes(('FORM:DATA REAL,32' + wr_termination).encode()))  # only for trace request
                card.write(bytes((':TRAC:DATA? TRACE1' + wr_termination).encode()))
                card.write(bytes(('++read eoi' + wr_termination).encode()))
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

                    if int(self.board_no) == 20:
                        lock_usb_gpib1.release()
                    else:
                        lock_usb_gpib2.release()
                    self.agilent_binary()

            except Exception as ex:
                fmeter.get_kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex))
                # lock_gpib_eth_2.release()

                if self.agilent_cntr > int(3):
                    try:
                        card.close()
                    except:
                        fmeter.get_kernel().app.logger.warning('Agilent no card')
                        #TODO event_usb_gpib.set()
                        if int(self.board_no) == 20:
                            lock_usb_gpib1.release()
                        else:
                            lock_usb_gpib2.release()
                    finally:
                        raise CommunicationError
                else:
                    time.sleep(5)
                    self.agilent_cntr = +1
                    #TODO event_usb_gpib.set()
                    lock_usb_gpib1.release()
                    if int(self.board_no) == 20:
                        lock_usb_gpib1.release()
                    else:
                        lock_usb_gpib2.release()

                # print('finish 2 board query:'+str(self.read_str))
            finally:
                #TODO event_usb_gpib.set()
                if int(self.board_no) == 20:
                    lock_usb_gpib1.release()
                else:
                    lock_usb_gpib2.release()
                #print('BINARY RELEASE --- with usb gpib on release:' + str(self.addressing) + ';status:' + str(lock_usb_gpib1))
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

                    lock_gpib_eth_2.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock_gpib_eth_2.release()

                if int(self.board_no) == 11:
                    # buff = self.card.query('++read eoi')

                    lock_gpib_eth_1.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock_gpib_eth_1.release()

                if int(self.board_no) == 20:
                    # buff = self.card.query('++read eoi')

                    lock_pci_gpib.acquire()

                    self.card.write('++auto 0')

                    self.card.write('++auto 1')
                    self.read_str = self.card.read()

                    lock_pci_gpib.release()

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

        '''
        def open_resource_tcp(self):

            # self.tcp_lock.acquire() #lock to current instance

            card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            card.settimeout(self.timeout)

            card.connect((self.ip_addr, int(self.ip_port)))

            card.close()

            # self.tcp_lock.release()

            return 0
        '''


        '''

        def write_tcp(self, string_wr):

            # self.tcp_lock.acquire()  # lock to current instance

            try:
                self.card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

                self.card.connect((self.ip_addr, int(self.ip_port)))
                self.card.settimeout(self.timeout)

                self.card.sendall(bytes(string_wr.encode()))

                self.card.sendall(bytes(self.write_termination.encode()))

            except Exception as ex_qr:
                fmeter.kernel().fmeter.logger.warning('OCC error TCP/IP write:' + str(ex_qr))
                self.card.close()
                self.tcp_lock.release()
                raise

            self.card.close()

            # time.sleep(0.01)

            # self.tcp_lock.release()

            return 0
        '''

        '''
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
                
                try:
                    self.card.connect((self.ip_addr, int(self.ip_port)))
                except ConnectionRefusedError:
                    current_kernel.fmeter.logger.warning('Occ conn refused err')
                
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
                fmeter.kernel().fmeter.logger.warning('OCC error TCP/IP query:' + str(ex_qr))
                self.card.close()
                # self.tcp_lock.release()
                raise
            # print('/////////////:' + str(read_in_str.strip(str(self.read_termination))))
            self.read_str = read_in_str.strip(';\r')  # (''.join(list_result))

            self.card.close()
            # self.tcp_lock.release()

            return self.read_str
        '''


        def wait_for_srq(self):
            # TODO this function observe the SRQ of the didecated instrument, and waiting till an event
            # TODO similar to "query"
            if self.board_type == 'gpib':
                if int(self.board_no) == 10:


                    lock_gpib_eth_2.acquire()

                    # print('ACQUIRE gpib 2 in QUERY:' + str(lock_gpib_eth_2))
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
                        fmeter.get_kernel().app.logger.warning('OCC error ETH GPIB HP true query:' + str(ex_qr))
                        # lock_gpib_eth_2.release()
                        '''

                        if self.eth_gpib1_cntr_srq>int(10):
                            try:
                                self.card.close()
                            except:
                                fmeter.kernel().fmeter.logger.warning('ETH GPIB HP Not available xisted card:')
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
                            fmeter.get_kernel().app.logger.warning('ETH GPIB HP Not available xisted card:')
                        #event2.set()
                        lock_gpib_eth_2.release()
                        # raise CommunicationError
                    #event2.set()
                    lock_gpib_eth_2.release()
                    # print('RELEASE gpib 2 in QUERY:' + str(lock_gpib_eth_2))

                if int(self.board_no) == 20:
                    #print('3 board srq request')
                    # for HP urh!!!!!!!!!!!!!!!!!!!!!!!!!

                    lock_pci_gpib.acquire()
                    try:
                        # put here the resource opening
                        self.card = self.rm.open_resource(str(ResourceManager.usb_card_port1)+'::INSTR', write_termination='\r',
                                                          read_termination='\n')
                        self.card.timeout = self.timeout
                        self.srq_tmo = 100  # in sec
                        self.srq_stat = False

                        # self.card.write(self.addressing)
                        time.sleep(0.5)
                        fmeter.get_kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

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

                        fmeter.get_kernel().app.logger.warning('OCC err gpib usb query:' + str(ex_qr))
                        raise CommunicationError
                    finally:
                        self.card.close()
                        lock_pci_gpib.release()

                if int(self.board_no) == 11:
                    # print('1 board query:' + str(string_qr))
                    # for FFT!!!!!!!!!!!!!!!!!!!!!!!!!
                    lock_gpib_eth_1.acquire()
                    '''
                    event1.wait()
                    event1.clear()
                    '''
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
                        fmeter.get_kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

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
                        fmeter.get_kernel().app.logger.warning('OCC error ETH GPIB FFT query:' + str(ex_qr))
                        # lock_gpib_eth_1.release()

                        try:
                            self.card.close()
                        except:
                            fmeter.get_kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                            #event1.set()
                            lock_gpib_eth_1.release()
                            raise CommunicationError

                    try:
                        self.card.close()
                    except:
                        fmeter.get_kernel().app.logger.warning('ETH GPIB FFT Not available xisted card:')
                    lock_gpib_eth_1.release()
                    #event1.set()


        def write_with_check(self, message):
            # this function required, it checks the tcp socket
            #print('state check')
            # if occur some error it call the original function again
            # cycling number is 3
            #TODO automatically check


            self.i_check=0
            self.com_fault=False
            print('gyökérzet: ', self.card, '\nm: ', message)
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

                print(status)
            return status

        def read_with_check(self):
            #TODO automatically check the read result


            self.i_check=0
            self.com_fault=False
            self.read_result=None
            while self.i_check<5:

                try:
                    self.read_result=self.card.read()
                    self.com_fault=False
                    #print('READ string in qry:'+str(self.read_result))
                except:
                    self.read_result=None
                    self.com_fault=True


                if (self.read_result!=None or self.read_result!='') and self.com_fault==False:

                    break
                elif self.i_check==5 and (self.com_fault==True):
                    # todo call the funct again 5 times in sum

                    raise CommunicationError
                else:
                    status = -1
                time.sleep(10)
                self.i_check+=1


            return self.read_result

        def safe_card_close(self):
            #close the used interface, and if not exist just pass
            try:
                self.card.close()
            except Exception as ex:
                pass

            return 0


        def gpib_set_write_termination(self):
            #TODO only for eth-gpib and usb-gpib cards
            #set the terminations


            if self.write_termination=='\r':

                self.write_with_check('++eos 1')
                #self.write_with_check('++eoi 1')

            elif self.write_termination=='\r\n':
                self.write_with_check('++eos 0')
                #self.write_with_check('++eoi 1')

            elif self.write_termination=='\n':
                self.write_with_check('++eos 2')
                #self.write_with_check('++eoi 1')

            else:
                #append nothing to the instrument commands
                self.write_with_check('++eos 3')

            if self.use_eoi==False:
                #disable eoi in write termination
                self.write_with_check('++eoi 0')
            else:
                #enable eoi usage
                self.write_with_check('++eoi 1')


        
        def gpib_set_read_termination(self):


            if self.read_termination=='\r':
                self.write_with_check('++eot_enable 1')  #enables disables char append while reading or writing from instrument
                self.write_with_check('++eot_char 13')

            elif self.read_termination=='\n':
                self.write_with_check('++eot_enable 1')
                self.write_with_check('++eot_char 10')

            else:
                self.write_with_check('++eot_enable 0') #disable char attaching when eoi detected

            return 0




        def gpib_configure(self):

            #LATER do the whole configuration here
            #TODO not separate the GPIB boards! -->refactor


            return 0

def serial_param_fraction_and_set(serial_parameters):
        spec_cmd=None

        try:
            serial_args = str(serial_parameters).split('::')
        except:
            serial_args = str(serial_parameters)
        print('serial args:' + str(serial_args))

        serial_parameters = ['BAUDRATE', 'PARITY', 'BITS', 'STOP', 'FLWCNT', 'QRYCMD']
        ordered_args = [None] * len(serial_parameters)
        for i_req in range(0, len(serial_parameters), 1):
            i_given = 0
            while i_given < len(serial_args):
                # for i_given in range(0, len(serial_args), 1):
                if str(serial_parameters[i_req]) == str(serial_args[i_given].split(':')[0]):
                    ordered_args[i_req] = str(serial_args[i_given]).split(':')[1]

                    break
                i_given += 1

        # communication config
        #spec_cmd=ordered_args[5]

        return ordered_args

