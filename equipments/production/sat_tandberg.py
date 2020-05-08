import time
import time
import pysnmp
from pysnmp.hlapi import *
from equipments.equipment_base import *
from pprint import pprint
import json
from fmeter.common import AddressPeel as peel
from fmeter.exceptions import CommunicationError


SNMP_PORT = 161



@kernel.service_decorator('sat_tandberg_eq')
class EquipmentSATTandberg(Equipment):
    lock_state = False

    def config(self, parameters):
        print('config init pars:'+str(parameters))
        visa_addr = str(parameters['ip_addr_f'])
        #port = str(parameters['port_f'])
        symbol_rate =int(parameters['symbol_rate_f'])
        fec_rate = int(parameters['fec_rate_f'])
        freq_set = int(parameters['freq_set_f'])
        lnb_freq = int(parameters['lnb_freq_f'])
        freq_search_range = int(parameters['freq_search_range_f'])
        pol_select = int(parameters['pol_select_f'])
        lnb_switch = int(parameters['lnb_switch_f'])
        lnb_22khz = int(parameters['lnb_22khz_f'])
        spectr_sense = int(parameters['spectr_sense_f'])
        inp_roll_off = int(parameters['inp_roll_off_f'])
        inp_mod_type = int(parameters['inp_mod_type_f'])
        input_no=int(parameters['input_no_f'])

        peel_proc = peel(visa_addr)
        ip_addr = peel_proc.addr_peel()
        port = peel_proc.get_ip_port()
        #ip_addr='10.0.1.10'
        #port=161

        self.check_parameters(["ip_addr_f", "port_f", "symbol_rate_f", "fec_rate_f", "freq_set_f", "lnb_freq_f",
                               "freq_search_range_f", "pol_select_f", "lnb_switch_f", "lnb_22khz_f",
                               "spectr_sense_f", "inp_roll_off_f", "inp_mod_type_f", "input_no_f"], parameters)

        #print('current input:'+str(input_no))
        oid = {'1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.2.'+str(input_no): symbol_rate,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.3.'+str(input_no): fec_rate,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.5.'+str(input_no): freq_set,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.6.'+str(input_no): lnb_freq,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.7.'+str(input_no): freq_search_range,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.8.'+str(input_no): pol_select,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.10.'+str(input_no): lnb_switch,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.11.'+str(input_no): lnb_22khz,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.13.'+str(input_no): spectr_sense,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.15.'+str(input_no): inp_roll_off,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.2.1.16.'+str(input_no): inp_mod_type,
               '1.3.6.1.4.1.1773.1.3.200.4.3.3.2.1.0': str(input_no+1)}

        #print(oid)

        for f in oid:
            #print(f)
            g = setCmd(SnmpEngine(),
                       # UsmUserData('usr-md5-des', 'authkey1', 'privkey1'),
                       CommunityData('private', mpModel=0),

                       # CommunityData('public'),
                       UdpTransportTarget((str(ip_addr), int(port))),
                       ContextData(),
                       ObjectType(ObjectIdentity(f), Integer(oid[f])))
            #print(g)
            #print(next(g))

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        visa_addr = str(parameters['ip_addr_f'])
        peel_proc = peel(visa_addr)
        ip_addr = peel_proc.addr_peel()
        port = peel_proc.get_ip_port()

        interval = int(parameters["interval"])
        period = int(parameters["period"])
        port=161
        # TODO request the current lock state
        self.lock_state = True


        #if the tandberg not locked the measure will not perform

        for x in range(0, int(interval / period)):
                start_time = time.time()

                oid = {# BER request
                        '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.1.0':'ber',


                        # EBN margin request
                        '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.2.0':'ebn_margin',

                        # Special status for only S2 card
                        # s2 signal level request
                        '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.4.0':'signal_level',
                        # Signal to noise ratio request (CNR)
                        '1.3.6.1.4.1.1773.1.3.200.4.3.3.1.6.3.0':'cn_ratio',
                        # get general current lock state
                        '1.3.6.1.4.1.1773.1.3.200.4.1.1.0': 'lock_state',
                }

                sum_result=""
                i=0
                datas = dict()
                for f in oid:
                    g = getCmd(SnmpEngine(),
                               # UsmUserData('usr-md5-des', 'authkey1', 'privkey1'),
                               CommunityData('public', mpModel=0),

                               # CommunityData('public'),
                               UdpTransportTarget(('10.0.1.10', 161)),
                               ContextData(),
                               ObjectType(ObjectIdentity(f)))
                    #print(g)
                    meas_result = (next(g))
                    print('current full:'+str(meas_result))

                    value = str(meas_result[3])
                    value_sp = value.split('payload')
                    try:
                        value_data = (value_sp[2]).split('>')
                        value_data = value_data[0]
                    except IndexError:
                        raise CommunicationError
                    #print(value_data)
                    forwarded_data = value_data.replace(']', ' ')
                    forwarded_data = forwarded_data.replace('[', ' ')

                    #print('act forward value:'+str(forwarded_data)+str(oid[f]))
                    #print('act forward value:' + str(forwarded_data))

                    measurement=str(forwarded_data)

                    if i!=0:
                        sum_result=sum_result+', '+str(oid[f])+'='+str(float(forwarded_data))
                    else:
                        sum_result=str(oid[f])+'='+str(float(forwarded_data))

                    i=i+1

                    datas[oid[f]]=float(forwarded_data)


                #print('dicted in tandberg:'+str((datas)))

                current_lock = datas['lock_state']
                datas['ber'] = self.ber_conversion(int(datas['ber']))  # transform BER
                datas['ebn_margin'] = self.margin_conversion(int(datas['ebn_margin']))  # transform BER
                datas['cn_ratio'] = self.cnr_conversion(int(datas['cn_ratio']))  # transform BER

                if int(current_lock) == 2:
                    yield dict(time=start_time, result=datas)
                else:
                    result = dict(signal_level=int(0),
                                  cn_ratio=int(0),
                                  ebn_margin=int(0),
                                  ber=0,
                                  lock_state=3)
                    yield dict(time=start_time, result=result)
                    break

                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)

    @staticmethod
    def ber_conversion(input_ber, ber_start=10**-8, ber_step=10**-9):
        """
        Converts the BER in the following rules
        Bit Error Rate of input signal (units =1E-9), 0.. 4294967295
        BER interval 1E-8 -->

        :param input_ber:
        :param ber_start: lowest BER sensitivity
        :param ber_step:
        :return: converted ber value
        """

        return (ber_step * int(input_ber)) + ber_start

    @staticmethod
    def cnr_conversion(input_cnr):


        return (input_cnr/100)

    @staticmethod
    def margin_conversion(inp_margin):


        return (inp_margin/100)
