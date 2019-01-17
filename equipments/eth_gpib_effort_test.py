#this function only for testing the eth-gpib
#import eth_gpib
import visa
import time


def effort_test():
    rm=visa.ResourceManager('@py')
    card = rm.open_resource('TCPIP::10.0.1.5::1234::SOCKET', read_termination='\n', write_termination='\n')
    #call only the eth_gpib module
    card.write('++eos 3')
    card.write('++eoi 1')
    card.write('++read_tmo_ms 3000')
    # card.write('++addr 18')
    card.write('++eot_enable 0')
    card.write('++mode 1')
    # card.write('++read eoi')
    card.write('++addr 18')
    time.sleep(0.5)

    card.write('++auto 0')
    card.write('RL?')
    card.write('++read eoi')

    read_str = str(card.read())

    print('resp:'+str(read_str))


    time.sleep(0.5)

    card.write('++auto 0')
    card.write('TRA?')
    card.write('++read eoi')

    read_str = str(card.read())

    print('resp:' + str(read_str))
    # print('res from read:'+str(self.read_str))

while(1):
    effort_test()