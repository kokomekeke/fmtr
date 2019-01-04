import visa
import time
import socket
from visa import constants

def with_pyvisa():
    rm=visa.ResourceManager('@py')



    inst=rm.open_resource("TCPIP::10.0.1.6::5555::SOCKET", write_termination='\n', read_termination='\n')

    inst.timeout=25000
    #inst.set_visa_attribute(constants.VI_ATTR_TMO_VALUE, 1)
    print('begin to read')
    while (1):
        print('TRY to read idn')
        inst.write('*IDN?')
        time.sleep(2)
        idn=inst.read()
        print('IDN from esmb:'+str(idn))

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
    while(1):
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

def nra_request():
    BUFFER_SIZE = 1000


    print('get ESMB id')
    string = 'SPECTRUM? ACT'  # fix the required baud rate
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

    while (1):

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
            print('final evaluation:'+str(list_result))




#with_pyvisa()
#with_socket()
nra_request()