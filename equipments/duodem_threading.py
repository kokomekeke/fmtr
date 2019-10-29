import sys
import threading
import visa
import time
from fmeter.measurements.base import fmeter

from equipments import duodem_phy, duodem_functions
#from equipments import duodem
from fmeter.exceptions import CommunicationError, OpenError


class Fetch(threading.Thread):

    def __init__(self,  name_str):


        self.name_str=name_str
        print('act name:'+str(name_str))


    def run(self, seq, port_read):
        self.seq=seq
        #my_duodem = duodem_phy.duodem()
        my_duodem = fmeter.get_kernel().service('duodem_phy')

        #time.sleep(0.6)
        #print('command:'+str(self.command))
        #the 0. is only for start the continous read
        if (self.seq==0):

            read=my_duodem.read_byte(port_read)
            print('readed in threading:'+str(read))

            #TODO ('kill all threads  in duodem')
            #raise OpenError
        else:
            #duodem_functions.temperature_request(1)
            #if not zero go on
            print('end')

        return 0