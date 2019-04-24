#this function only for testing the eth-gpib
#import eth_gpib
import visa
import time


def effort_test_hp(addr):

    rm=visa.ResourceManager('@py')
    card = rm.open_resource('TCPIP::10.0.1.5::1234::SOCKET', read_termination='\n', write_termination='\n')
    #call only the eth_gpib module
    card.timeout=10000
    card.write('++eos 2')
    card.write('++eoi 1')
    card.write('++read_tmo_ms 3000')

    card.write('++eot_enable 0')
    card.write('++mode 1')
    card.write('++read eoi')
    card.write('++addr '+str(addr))
    time.sleep(0.5)

    card.write('++auto 0')
    card.write('RL?')
    card.write('++read 10')

    try:

        read_str = str(card.read())


        print('resp:'+str(read_str))


        time.sleep(0.5)

        card.write('++auto 0')
        card.write('TRA?')
        card.write('++read eoi')

        read_str = str(card.read())

        print(str(time.time())+'resp:' + str(read_str))
        # print('res from read:'+str(self.read_str))
        print('SUCC on ADDR:'+str(addr))
    except:
        print('ERROR on addr:'+str(addr))
    card.close()

''' 
def hp_simple_test():
    rm = visa.ResourceManager('@py')

    # TODO try open close connection in each round
    card = rm.open_resource('TCPIP::10.0.1.8::1234::SOCKET', read_termination='\n', write_termination='\n')

    card.timeout = 10000
    card.write('++mode 1')
    card.write('++auto 0')
    card.query('RL?')
    card.
'''

def effort_test_fft():
    rm = visa.ResourceManager('@py')

    #TODO try open close connection in each round
    card = rm.open_resource('TCPIP::10.0.1.8::1234::SOCKET', read_termination='\n', write_termination='\n')

    card.timeout=10000
    card.write('++mode 1')
    card.write('++eot_enable 1')
    card.write('++eot_char 10')

    card.write('++eos 3')
    card.write('++eoi 1')

    card.write('++read_tmo_ms 3000')


    card.write('++addr 8')
    time.sleep(0.5)
    #app.kernel().app.logger.warning("eth gpib write for hp addr:" + str(self.addressing))

    card.write('YSCUPDB40')
    time.sleep(2)
    card.write('MSPECTRM')
    time.sleep(2)
    card.write('POWERSCP')
    time.sleep(2)
    card.write('LINFRES')
    time.sleep(2)
    card.write('SINGLET')  # single display mode
    time.sleep(2)

    # delay 12.5sec
    card.write('FRANGKHZ100')  # set up the upper frequency range to 100KHz
    time.sleep(2.5)
    # self.instance.write('STRFHZ0')
    # time.sleep(5)
    # self.instance.write('STPFHZ80000')
    # time.sleep(5)
    #self.start_freq_m = int(1000 * self.start_freq)
    card.write('STRFMHZ74800000')
    time.sleep(5)

    card.write('STPFMHZ75200000')
    time.sleep(5)


    card.write('CHANNEL1')  # refer to A



    card.write('++auto 0')
    card.write('LWBAND?')
    time.sleep(1)
    card.write('++read 10')
    # card.write('++auto 1')
    time.sleep(1)
    # card.write('++read eoi')
    read_str = card.read()
    print('Curr read:'+str(read_str))


def effort_test_agilent(addr):

    rm=visa.ResourceManager('@py')
    #card = rm.open_resource('TCPIP::10.0.1.5::1234::SOCKET', read_termination='\n', write_termination='\n')

    card = rm.open_resource('ASRL/dev/ttyUSB0::INSTR', write_termination='\r',
                                      read_termination='\n')

    print('card query' + str(card.query('++addr')))
    #call only the eth_gpib module
    card.timeout=10000
    card.write('++eos 2')
    card.write('++eoi 1')
    card.write('++read_tmo_ms 3000')

    print('try to write instructions')
    card.write('++eot_enable 0')
    card.write('++mode 1')
    card.write('++read eoi')
    card.write('++addr '+str(addr))
    time.sleep(0.5)

    card.write('++auto 0')
    card.write('*IDN?')
    card.write('++read 10')
    print('try to read response')

    try:

        read_str = str(card.read())


        print('resp:'+str(read_str))


        time.sleep(0.5)

        card.write('++auto 0')
        card.write('*IDN?')
        card.write('++read eoi')

        read_str = str(card.read())

        print(str(time.time())+'resp:' + str(read_str))
        # print('res from read:'+str(self.read_str))
        print('SUCC on ADDR:'+str(addr))
    except Exception as ex:
        print('ERROR on addr:'+str(addr)+';'+str(ex))
    card.close()

def socket_request(addr):

    rm=visa.ResourceManager('@py')
    #card = rm.open_resource('TCPIP::10.0.1.5::1234::SOCKET', read_termination='\n', write_termination='\n')

    card = rm.open_resource('TCPIP::10.0.1.6::5555::SOCKET', write_termination='\n',
                                      read_termination='\n')

    print('card query'+str(card.query('*IDN?')))

def prologix_ver_req():
    rm = visa.ResourceManager('@py')
    # card = rm.open_resource('TCPIP::10.0.1.5::1234::SOCKET', read_termination='\n', write_termination='\n')

    card = rm.open_resource('ASRL/dev/ttyUSB0::INSTR', write_termination='\r',
                            read_termination='\n')

    card.timeout=100000

    print('card query' + str(card.query('++ver')))
    print('card query' + str(card.query('++addr')))
    print('card query' + str(card.query('++srq')))


    card.write('++addr 20')
    card.write('++auto 0')

    '''
    self.write_instance('SENS:SWE:POIN ' + str(self.points_num))

        print('query instance12')
        self.write_instance('SENS:SWE:POIN '+str(self.points_num))
    '''
    card.write('SENS:SWE:POIN 3001')
    time.sleep(4)
    print('QRY start')
    qr_begin = time.time()

    card.write(':TRAC:DATA? TRACE1')
    resp=card.query('++read 10')
    qr_end = time.time()
    print('IDN:'+str(resp))
    print('LEN of data'+str(len(resp.split(','))))
    print('QRY time:'+str(qr_end-qr_begin))




#while(1):
#for i in range(1,30, 1):
#effort_test_agilent(20)
#effort_test_fft()
#effort_test_agilent(20)
#prologix_ver_req()