import sys
import threading
import visa
import time
from equipments import duodem_phy, duodem_functions


class Fetch(threading.Thread):

    def __init__(self,  name_str):


        self.name_str=name_str
        print('act name:'+str(name_str))


    def run(self, seq):
        self.seq=seq

        #time.sleep(0.6)
        #print('command:'+str(self.command))
        #the 0. is only for start the continous read
        if (self.seq==0):
            read=duodem_phy.duodem.read_byte(1)
            print('readed:'+str(read))
        else:
            #duodem_functions.temperature_request(1)
            #if not zero go on
            print('end')

        return 0