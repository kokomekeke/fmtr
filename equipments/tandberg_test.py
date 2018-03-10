import time
import pysnmp
from pysnmp.hlapi import *
from equipments.equipment_base import *
from pprint import pprint


SNMP_PORT = 161


#initial parameters
symbol_rate=2
fec_rate=1
freq_set=1270000
lnb_freq=1290000
freq_search_range=2000000
pol_select=2
lnb_switch=1
lnb_22khz=1
lnb_boost=1
spectr_sense=2
inp_roll_off=1
inp_mod_type=1
outp_mode=1
range_mode=1



#the instrument include S2 card type
'''
oid = [#select input
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.1.0', #it can vary from 0 to 5
                    #Receiver basic setups#####################################################################
                    #frequency setting consider we need concate to the least char to sign which rf input do we choose
                    #'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.1.4', #key
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.2.4', #symbol rate
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.3.4', #FEC rate
                    #'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.4.4' #Tune freq
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.5.4', #Freq set
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.6.4', #LNB freq
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.7.4', #freq search range
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.8.4', #polarization select
                    #'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.9.4', #mod request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.10.4', #LNB on/off
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.11.4', #LNB 22 kHz
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.12.4', #LNB boost
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.13.4',    #spectrum sense setup
                    #'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.14.4',    #sat gain
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.15.4',    #input roll-off setup
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.16.4',    #input modulation type
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.17.4',    #output mode
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.18.4'     #range mode

       ]
'''
oid={'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.2.4':symbol_rate,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.3.4':fec_rate,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.5.4':freq_set,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.6.4':lnb_freq,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.7.4':freq_search_range,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.8.4':pol_select,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.10.4':lnb_switch,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.11.4':lnb_22khz,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.12.4':lnb_boost,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.13.4':spectr_sense,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.15.4':inp_roll_off,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.16.4':inp_mod_type,
     '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.17.4':outp_mode,
    '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.18.4':range_mode}

print(oid)
print('param'+str(oid['1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.2.4']))

for f in oid:
        print(f)
        g = setCmd(SnmpEngine(),
                   # UsmUserData('usr-md5-des', 'authkey1', 'privkey1'),
                   CommunityData('private', mpModel=0),

                   # CommunityData('public'),
                   UdpTransportTarget(('10.0.1.10', 161)),
                   ContextData(),
                   ObjectType(ObjectIdentity(f),Integer(oid[f])))
        print(g)
        print(next(g))




oid = [#select input, input request
                    #'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.1.0', #it can vary from 0 to 5
                    #General input datas
                    #BER request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.1.0',
                    #EBN margin request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.2.0',

                    #Special status for only S2 card
                    #s2 signal level request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.4.0',
                    #Signal to noise ratio request (CNR)
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.3.0',
                    #s2 mod type request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.2.0',
                    #s2 FEC rate request
                    '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.1.0'

       ]

for f in oid:
        g = getCmd(SnmpEngine(),
                   # UsmUserData('usr-md5-des', 'authkey1', 'privkey1'),
                   CommunityData('public', mpModel=0),

                   # CommunityData('public'),
                   UdpTransportTarget(('10.0.1.10', 161)),
                   ContextData(),
                   ObjectType(ObjectIdentity(f)))
        print(g)
        meas_result=(next(g))
        print(meas_result)

        value=str(meas_result[3])
        value_sp=value.split('payload')
        value_data=(value_sp[2]).split('>')
        value_data=value_data[0]
        print(value_data)
        forwarded_data=value_data.replace( ']', ' ')
        forwarded_data=forwarded_data.replace( '[', ' ')

        print('final for:'+str(forwarded_data))
