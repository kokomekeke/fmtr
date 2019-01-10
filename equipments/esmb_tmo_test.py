####NOT part of the system, only for phy test######
import visa
import time
import socket
from visa import constants
import serial
#from eth_gpib import test_resource_manager


def with_pyvisa():
    rm=visa.ResourceManager('@py')



    inst=rm.open_resource("TCPIP::10.0.1.6::5555::SOCKET", write_termination='\n', read_termination='\n')

    inst.timeout=25000
    #inst.set_visa_attribute(constants.VI_ATTR_TMO_VALUE, 1)
    print('begin to read')
    i=1
    while (i<1000):
        print('TRY to read idn')
        inst.write('*IDN?')
        time.sleep(2)
        idn=inst.read()
        print('IDN from esmb:'+str(idn))
        i+=1

def with_socket():
    BUFFER_SIZE = 1000
    TCP_PORT = 23  # config via telnet

    print('get ESMB id')
    string = '*IDN?'  # fix the required baud rate
    termination_char = '\n'


    message = bytes(string.encode())

    termination_char = bytes(termination_char.encode())



    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(10)

    s.connect(('10.0.1.6', 5555))
    i=0
    while(i<1000):
        s.send(message)

        print(message)
        s.send(termination_char)
        print(termination_char)
        time.sleep(2)
        data = s.recv(BUFFER_SIZE)
        #s.close()

        #print("received data:", data)
        stringdata = data.decode('utf-8')
        print('IDN FINISH/////////////:'+str(stringdata))
        i+=1

def nra_request():
    BUFFER_SIZE = 1000


    print('get ESMB id')
    string = 'SWEEP_STATE?'  # fix the required baud rate
    termination_char = ';'

    message = bytes(string.encode())

    termination_char = bytes(termination_char.encode())

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(10)

    s.connect(('10.0.1.7', 55555))

    s.send(message)

    #print(message)
    s.send(termination_char)

    list_result=[]

    i=0

    while (i<1000):

        #print(termination_char)
        time.sleep(0.01)
        data = s.recv(BUFFER_SIZE)
        # s.close()


        #print("".join(fragments))

        # print("received data:", data)
        stringdata = data.decode('utf-8')

        list_result.append(stringdata)
        #print('SWE FINISH/////////////:' + str(list_result))
        #TODO if list_result contain tarmination break
        if ';' in str(list_result):
            read_in_str = ''.join(list_result)
            print('final evaluation:'+str(read_in_str))
        i+=1

def test_gpib_tmo():
    rm = visa.ResourceManager('@py')

    print(rm.list_resources())
    # TODO try to open the device before open resource

    inst = rm.open_resource('GPIB0::8::INSTR', write_termination='\n', read_termination='\n')
    inst.timeout = 3000
    print('succesfully open dev')


    print('write test begin')
    # TODO write test
    time.sleep(5)
    stat = inst.write('FRANGKHZ100')


    # TODO raise some tmo exception
    print('curr stat;' + str(stat))
    if stat ==constants.StatusCode.success:
        print('succeded gpib instruction')
    print('write test over')
    time.sleep(5)
    stat = inst.write('FRANGKHZ100')
    print('curr stat;' + str(stat))

def test_gpib_query_tmo():
    rm = visa.ResourceManager('@py')

    print(rm.list_resources())
    # TODO try to open the device before open resource

    inst = rm.open_resource('GPIB0::8::INSTR')
    inst.timeout = 3000
    print('succesfully open dev')
    print('write test begin')
    # TODO write test
    time.sleep(5)
    stat = inst.write('REQDTN')
    # TODO raise some tmo exception
    print('curr stat;' + str(stat))
    read_str = inst.read()
    # TODO raise some tmo exception
    print('curr stat;' + str(stat))

    if stat != constants.StatusCode.success and read_str == '':
        # it happens when at least 1 gpib inst is connected to the gpib-pci card
       print('errr happened')
    print('write test over')
    time.sleep(5)
    stat = inst.query('REQDTN')
    print('curr stat;' + str(stat))
    stat = inst.read()
    # TODO raise some tmo exception
    print('curr stat;' + str(stat))

def test_serial_tmo():
    # note: if no flow control all instructions will be accepted and return with succes

    rm = visa.ResourceManager('@py')

    print(rm.list_resources())
    # TODO try to open the device before open resource

    inst = rm.open_resource('ASRL/dev/ttyS6::INSTR', write_termination='\r\n', read_termination='\r')
    inst.timeout = 3000
    inst.baudrate=2400
    inst.parity=constants.Parity.odd
    inst.data_bits=7
    inst.set_visa_attribute(constants.VI_ATTR_ASRL_FLOW_CNTRL,
                                 constants.VI_ASRL_FLOW_RTS_CTS)

    print('succesfully open dev')

    print('write test begin')
    # TODO write test
    time.sleep(5)
    stat = inst.write('A00R1')

    # TODO raise some tmo exception
    print('curr stat;' + str(stat[1]))
    if stat[1] == constants.StatusCode.success:
        print('succeded gpib instruction')
    print('write test over')
    time.sleep(5)
    stat = inst.write('A00R1')
    print('curr stat;' + str(stat))

def test_serial_query_tmo():
    # note: if no flow control all instructions will be accepted and return with succes

    rm = visa.ResourceManager('@py')

    print(rm.list_resources())
    # TODO try to open the device before open resource

    inst = rm.open_resource('ASRL/dev/ttyS1::INSTR', write_termination='\r\n', read_termination='\r')
    inst.timeout = 30000
    inst.baudrate=2400
    inst.parity=constants.Parity.odd
    inst.data_bits=7
    inst.set_visa_attribute(constants.VI_ATTR_ASRL_FLOW_CNTRL,
                            constants.VI_ASRL_FLOW_RTS_CTS)

    print('succesfully open dev')

    print('write test begin')
    # TODO write test
    time.sleep(5)
    stat = inst.query('A00L?')
    read_str = stat.strip('\nL')
    # TODO raise some tmo exception
    print('curr stat;' + str(read_str))

    # TODO raise some tmo exception
    print('curr stat;' + str(stat))
    if stat == constants.StatusCode.success:
        print('succeded gpib instruction')
    print('write test over')
    time.sleep(5)

def test_serial_status():
    # note: if no flow control all instructions will be accepted and return with succes

    rm = visa.ResourceManager('@py')
    '''
    print(rm.list_resources())
    # TODO try to open the device before open resource

    inst = rm.open_resource('ASRL/dev/ttyS8::INSTR', write_termination='\r\n', read_termination='\r')
    inst.timeout = 30000
    inst.baudrate=2400
    inst.parity=constants.Parity.odd
    inst.data_bits=7
    inst.set_visa_attribute(constants.VI_ATTR_ASRL_FLOW_CNTRL,constants.VI_ASRL_FLOW_RTS_CTS)
    print('succesfully open dev')
    #TODO request pin states
    cts=constants.VI_ATTR_ASRL_CTS_STATE
    print('cts state:'+str(cts)) #1073676462
    '''
    #open in serial

    card = serial.Serial('/dev/ttyS1', baudrate=2400, rtscts=1)
    card.bytesize = serial.SEVENBITS
    card.parity = serial.PARITY_ODD
    #pin1=card.getCTS() #OK if instr present it is true
    pin1=card.getCTS()
    print('curr pin1 stat:'+str(pin1))

    card.close()


def period_request_test():
    #todo do the same request as periodic
    instruments=['GPIB0::8::INSTR','GPIB11::18::INSTR','TCPIP0::10.0.2.18::1234::SOCKET','TCPIP0::10.0.1.7::55555::SOCKET','ASRL/dev/ttyS1::INSTR','TCPIP0::10.0.1.6::5555::SOCKET']
    for instrument in instruments:
        state = test_resource_manager(str(instrument), 'eth_gpib')
        print('curr address:'+str(instrument)+';curr instrument state:'+str(state))

def prologix_request():
    try:
        gpib_addr_to_check = 18

        gpib_eth_card = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        gpib_eth_card.connect(('10.0.1.5', int(1234)))

        gpib_eth_card.settimeout(10)

        gpib_inst_addr = '++addr 18\n'

        gpib_eth_card.send(gpib_inst_addr.encode())

        # gpib_eth_card.send(self.write_termination.encode())

        poll_instr = '++spoll 18\n'

        gpib_eth_card.send(poll_instr.encode())


        gpib_eth_card.send(('++status\n').encode())


        # time.sleep(0.01)


        data = gpib_eth_card.recv(1000)
        stringdata = data.decode('utf-8')
        read_in_str = str(stringdata).strip('\n')

        print('result rd string:'+str(read_in_str))
    except Exception as ex_qr:
        print('CURR exc occured')

    
        
        


    



#with_pyvisa()
#with_socket()
#nra_request()
#test_gpib_tmo()
#test_gpib_query_tmo()
#test_serial_tmo()
#test_serial_query_tmo()
#test_serial_status()
#period_request_test()
prologix_request()