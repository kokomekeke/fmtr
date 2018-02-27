import time
import pysnmp
from pysnmp.hlapi import *
from equipments.equipment_base import *

SNMP_PORT=100



@kernel.service_decorator('sat_tandberg_eq')
class EquipmentSATTandberg(Equipment):

    def config(self, parameters):
        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        self.check_parameters(["ip_addr_f", "port_f"], parameters)

        command="something"
        #initialize the instrument in snmp, setting all functions
        oid=['1.3.6.1.4.1.1773.1.3.200.4.2.1', #card selection
             '1.3.6.1.4.1.1773.1.3.200.4.3.1', #card retune
             ]
        for oid in ['1.3.6.1.4.1.1773.1.3.200.4.2.1']:

            g = setCmd(SnmpEngine(),CommunityData('public'),UdpTransportTarget((str(ip_addr), str(port))),ContextData(), ObjectType(ObjectIdentity(oid), str(command)))
            print(next(g))

        #getting all variables from the instruments, we need all the oid-s
        #get service health
        snmpEngine = SnmpEngine()
        for oid in ['1.3.6.1.4.1.1773.1.3.200.1.8.0']:
            
            g = getCmd(snmpEngine,CommunityData('public'),UdpTransportTarget((str(ip_addr), str(port))),ContextData(),ObjectType(ObjectIdentity(oid)))
            print(next(g))
        #set to continous measure mode start the triggering
        #request service is available?


    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])


        for x in range(0, int(interval / period)):
            start_time = time.time()

            # getting all variables from the instruments, we need all the oid-s
            #required oid's
            oid=['1.3.6.1.4.1.1773.1.3.200.2.1.1', #Transport stream id
                '1.3.6.1.4.1.1773.1.3.200.2.1.2', #Network id
                 '1.3.6.1.4.1.1773.1.3.200.2.1.3', #Original network id
                 '1.3.6.1.4.1.1773.1.3.200.2.1.4', #On sys type
                 #real measure results
                 '1.3.6.1.4.1.1773.1.3.200.4.1.1', #Ts lock state
                 '1.3.6.1.4.1.1773.1.3.200.4.1.2', #Ts packet length
                 '1.3.6.1.4.1.1773.1.3.200.4.1.3', #Bit rate
                 '1.3.6.1.4.1.1773.1.3.200.4.1.4', #Ber level
                '1.3.6.1.4.1.1773.1.3.200.4.1.5', #Meas level error
                 '1.3.6.1.4.1.1773.1.3.200.4.1.6', #card type
                 '1.3.6.1.4.1.1773.1.3.200.4.1.6'] #card tune type



            snmpEngine = SnmpEngine()
            for oid in ['1.3.6.1.2.1.2.2.1.8.1', '1.3.6.1.2.1.2.2.1.8.2']:
                g = getCmd(snmpEngine, CommunityData('public'), UdpTransportTarget((str(ip_addr), str(port))),
                           ContextData(), ObjectType(ObjectIdentity(oid)))
                print(next(g))

            measurement=""

            yield dict(time=start_time, result=measurement)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

