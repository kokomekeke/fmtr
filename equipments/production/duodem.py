from equipments.equipment_base import *
import time
import serial
from equipments import duodem_phy


@kernel.service_decorator('duodem_eq')
class EquipmentDuodem(Equipment):


    def config(self, parameters):
        #port=parameters['port']
        interval=parameters['interval']
        period=parameters['period']
        ch1_mod=parameters['ch1_mod_f']
        wbfm_noise_dam=parameters['wbfm_noise_dam_f']
        nbfm_noise_dam=parameters['nbfm_noise_dam_f']
        nbfm_vol=parameters['nbfm_vol_f']
        ch2_meas_mod=parameters['ch2_meas_mod_f']

        print('act config params:'+str(period)+str(ch1_mod)+','+str(wbfm_noise_dam)+','+str(nbfm_noise_dam)+','+str(nbfm_vol)+','+str(ch2_meas_mod)+',')


        #BASIC setter commands
        '''
        ch1_mod_f = 1
        duodem_phy.send_message('01000000010000000' + str(ch1_mod_f), 'tttyS1')  # ch1 modulation selection, last num is mod type
        wbfm_noise_dam_f = '00'
        duodem_phy.send_message('0100000002000000' + str(wbfm_noise_dam_f),
                     'tttyS1')  # ch1 wbfm_noise_dam_f choose, last two num is 0x00 or 0xFF
        nbfm_vol_f = '00000000'
        duodem_phy.send_message('0100000004' + str(nbfm_vol_f),
                     'tttyS1')  # ch1 nbfm_noise_dam_f choose, last eight num (4 byte)is the representation of volume

        #duodem_phy.send_message('0A', 'tttyS1')  # ACK for high priority instructions

        duodem_phy.send_message('1E', 'tttyS1')  # continous IF2 measure

        start_byte = '00'
        stop_byte = 'FF'
        duodem_phy.send_message('1F' + str(start_byte) + str(stop_byte),
                     'tttyS1')  # triggered IF2 measure send_message('1F', 'tttyS1') #continous IF2 measure

        duodem_phy.send_message('20', 'tttyS1')  # IF2 meas stop neccesarry to wait for ack

        duodem_phy.send_message('24', 'tttyS1')  # IF2 meas restart

        duodem_phy.send_message('27', 'tttyS1')  # RDS monitoring start, required to repet the 27 command in every 10 sec
        '''
        print("config finished")

    def measure(self, parameters):
        print('doudem during measure')

        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)

        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])



        print('read from duodem')

        interval = int(parameters["interval"])
        period = int(parameters["period"])


        for x in range(0, int(interval / period)):
            start_time = time.time()


            measure_result_n = '1000000000'
            measure_result_e = '2000000000'

            #we measure simultaniously the all channels
            if1_result=duodem_phy.send_message('22', 'tttyS1')  # IF1 meas result request

            print('if1_result'+str(if1_result))

            if2_result=duodem_phy.send_message('1E', 'tttyS1')  # continous IF2 measure

            print('if2_result'+str(if2_result))
                # refer to  ITU R-SM.128
            fm_max_result=duodem_phy.send_message('0B60', 'ttyS1')  # peak löket distribution
            print('fm_max_result'+str(fm_max_result))

            spectrum_result=duodem_phy.send_message('0B61', 'tttyS1')  # spectrum
            print('spectrum_result'+str(spectrum_result))

            res_n=200000
            res_e=100000


            yield dict(time=start_time, result_n=res_n,  result_e=res_e)  #, if1_result=if1_result, if2_result=if2_result, fm_max_result=fm_max_result, spectrum_result=spectrum_result )


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        '''
        if mode=="rds":
        #stop the measure
            duodem_phy.send_message('28', 'tttyS1')  # RDS monitoring stop
        '''