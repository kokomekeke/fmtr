from equipments.equipment_base import *
from pyvisa import  constants
import time



class job1():

    def fft(self):
        self.instance = self.resource_manager.open_resource('GPIB0::8::INSTR',
                                                            write_termination='\n', read_termination='\n')

        while(1):
            #det='SPECTRUM? ACT'
            #det='SPECTRUM_DETECTOR? 1,ACT,1,RMS,20001'
            #trac=(inst.query(det))
            #egy=trac.split("\r")

            #result=egy[3]

            #print(result)


            ffttrace = (self.query_instance('REQDT 2 2 2'))
            print(ffttrace)



class job2():
    def narda(self):

        self.instance = self.resource_manager.open_resource('TCPIP0::10.0.2.6::55555::SOCKET', write_termination=';', read_termination=';')


        while (1):
            # det='SPECTRUM? ACT'
            # det='SPECTRUM_DETECTOR? 1,ACT,1,RMS,20001'
            # trac=(inst.query(det))
            # egy=trac.split("\r")

            # result=egy[3]

            # print(result)

            time.sleep(1)

            det = 'SPECTRUM_DETECTOR? 1,ACT,1,RMS,2001'
            trac = (self.query_instance(det))
            egy = trac.split("\r")
            print(egy)

