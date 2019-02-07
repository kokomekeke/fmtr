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
    card.write('++addr 18')
    card.write('++eot_enable 0')
    card.write('++mode 1')
    card.write('++read eoi')
    card.write('++addr 18')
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


#while(1):
#for i in range(1,30, 1):
#effort_test_hp(18)
effort_test_fft()