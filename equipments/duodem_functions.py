import serial
import serial.tools.list_ports
import binascii
import time
import threading
from equipments import duodem_controller

from equipments import duodem_threading

from equipments import duodem_phy
#duodem_measure = fmeter.kernel().service('duodem_phy')
#print('act meas service:'+str(duodem_measure))


#t1 = duodem_threading.Fetch('reading')
#t2 = duodem_threading.Fetch('read_byte')
def duodem_process_start(port):
    duodem_controller.process_start(port)


def ch1_status(port):
    #observe 0x26
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('1E', port) #continous IF2 measure enabling


def ch2_results(port):
    #observe 0x25
    duodem_serial = duodem_phy.duodem()
    ch2_results_framed = duodem_serial.framing('0B04')  # req
    duodem_serial.query_message(ch2_results_framed, port)
    duodem_serial.reading( b'\xfe', b'\xff', port)


def spectrum_request(port):
    #x61 indicate the begin of the spectrum
    #observe 0xfb
    #observe end 0xfc, required length 171 bytes
    #we need observe the serial port continuously
    #the observation channel is the continuously pasting port "read_from(message, char_from)"

    duodem_serial = duodem_phy.duodem()
    spect_request_framed = duodem_serial.framing('0B61')  # req
    duodem_serial.send_message( spect_request_framed, port)
    duodem_serial.send_message('0B61', port)
    '''
    s = duodem_phy.duodem.read_byte('ttyS1')
    while (s != b'\x25'):
        s =  duodem_phy.duodem.read_byte('ttyS1')  # read till not occur a spectrum
        message = s
        if (s[0] == 97):
            print('act readed byte:' + str(message))

    i_m = 1
    message=''
    message_dec=''
    while (s != b'\xfc'):
        # while (s != b'\xff'):
        i = 1
        # while(s!=b'\xff' and i<8): #henche we separate byte after byte

        s =  duodem_phy.duodem.read_byte('ttyS1')  # read 1 bytes
        message = message + s
        message_dec = message_dec + ',' + str(int(s[0]))
        i = i + 1
        i_m = i_m + 1

    message_dec = str(int((s[0])))


    return message_dec
    '''

def worker(i):
    """thread worker function"""
    val=i%2
    print (val)

    if val==0:

        while(1):
            print('fft')
            time.sleep(1)
            duodem_phy.Fetch.run('command')

    else:

        while(1):
            print('hp')
            time.sleep(1)
            duodem_phy.Fetch.run('command')


def temperature_request(port):
    duodem_serial = duodem_phy.duodem()
    temperature_framed =duodem_serial.framing('0B04')  # req
    duodem_serial.send_message(temperature_framed, port)
    '''
    temperature=duodem_phy.duodem.read_byte( 1)
    #duodem_phy.duodem.reading(1, 'a', 'b')



    temperature=1

    print('raw data:'+str(temperature))


    temperature=duodem_phy.duodem.deframing(temperature)


    i=0
    flag=0
    temp_data=''
    while (1):
        try:
            act_char=temperature[i]
            print(act_char)
            if (act_char==4 or flag==1):
                flag=1
                temp_data=temp_data+','+("{0:{fill}8b}".format(int(act_char), fill='0'))

        except IndexError:
            break

        i=i+1

    #temp calculation
    spl_temp_data=temp_data.split(',')
    msb=spl_temp_data[2]

    lsb=spl_temp_data[3]

    temp_world=str(msb)+str(lsb)
    print(msb) #neglect the out of usage bits
    print( lsb) #neglecz the sign

    temp_final=''
    i=0
    while(i<11):
        temp_final=temp_final+temp_world[i]
        i=i+1


    print("tamp red:"+str(temp_final))



    temp_final=(int(temp_final, 2))*0.125

    print('temp final:'+str(temp_final))



    return temperature
    '''

def version_request(port):
    duodem_serial = duodem_phy.duodem()
    version_framed = duodem_serial.framing('0B0F')  # req
    version = duodem_serial.query_message(version_framed, port)
    print('raw data:' + str(version))
    version = duodem_serial.deframing(version)

    i = 0
    flag = 0
    temp_data = ''
    while (1):
        try:
            act_char = version[i]
            print(act_char)
            if (act_char == 15 or flag == 1):
                flag = 1
                temp_data = temp_data + ',' + str(act_char)

        except IndexError:
            break

        i = i + 1

    # temp calculation
    version=temp_data

    return version

def port_request(port):
    duodem_serial = duodem_phy.duodem()
    version_framed = duodem_serial.framing('0B08')  # req
    version = duodem_serial.query_message(version_framed, port)
    print('raw data:' + str(version))
    version = duodem_serial.deframing(version)

    i = 0
    flag = 0
    temp_data = ''
    while (1):
        try:
            act_char = version[i]
            print(act_char)
            if (act_char == 8 or flag == 1):
                flag = 1
                temp_data = temp_data + ',' + str(act_char)

        except IndexError:
            break

        i = i + 1

    # temp calculation
    version = temp_data

    return version



def distribution(port):
    # x60 indicate the begin of the spectrum
    #available only during the triggered measurements
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('0B60', port)
    duodem_serial.receive_message()

def rds_stop(port):
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('28', port)

    return 0

def hw_reset(port):
    print('reset has send to duodem')
    duodem_serial = duodem_phy.duodem()
    if2_cmd_framed = duodem_serial.framing('C0')  # req
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message(if2_cmd_framed, port)

    return 0


def rds_start(port):
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('27', port)
    #in every 10 sec we need repetition

    return 0

def if2_restart(port):
        print('if2 restart has send to duodem')
        duodem_serial = duodem_phy.duodem()
        if2_cmd_framed = duodem_serial.framing('24')  # req
        duodem_serial = duodem_phy.duodem()
        duodem_serial.send_message(if2_cmd_framed, port)


        return 0

def if1_stop(port):
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('23', port)

    return 0

def if1_result_request(port):
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('22', port)
    #every 10 sec we need repeat it
    return 0

def all_chanel_stop(port):
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('20', port)
    #stop both channels
    return 0

def triggered_if2_measure(start, stop, port):
    duodem_serial = duodem_phy.duodem()
    if2_cmd_framed = duodem_serial.framing('1F0000')  # req
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message(if2_cmd_framed, port)

    return 0

def cont_if2_measure(port):
    duodem_serial = duodem_phy.duodem()
    if2_cmd_framed = duodem_serial.framing('1E')  # req
    duodem_serial=duodem_phy.duodem()
    duodem_serial.send_message(if2_cmd_framed, port)
    #response is the results from th ch2

    return 0

def vol_set(port, nbfm_vol_f):
    nbfm_vol_f = '00000000'
    duodem_serial = duodem_phy.duodem()
    duodem_serial.send_message('0100000004' + str(nbfm_vol_f), port)  # ch1 nbfm_noise_dam_f choose, last eight num (4 byte)is the representation of volume

    return 0

def ch1_mod_sel(port, ch1_mod_f):
    duodem_serial = duodem_phy.duodem()
    ch1_mod_f = 1
    duodem_serial.send_message('01000000010000000' + str(ch1_mod_f),port)  # ch1 modulation selection, last num is mod type

    return 0

def wbfm_noise_dam_set(port, wbfm_noise_dam_f):
    duodem_serial = duodem_phy.duodem()
    wbfm_noise_dam_f = '00'
    duodem_serial.send_message('0100000002000000' + str(wbfm_noise_dam_f), port)  # ch1 wbfm_noise_dam_f choose, last two num is 0x00 or 0xFF

    return 0


def nbfm_noise_dam_set(port, nbfm_noise_dam_f):
    duodem_serial = duodem_phy.duodem()
    nbfm_noise_dam_f = '00'
    duodem_serial.send_message('0100000003000000' + str(nbfm_noise_dam_f), port)  # ch1 nbfm_noise_dam_f choose, last two num is 0x00 or 0xFF

    return 0



#print(temperature_request('/dev/ttyS7')) #operate
#print(version_request('/dev/ttyS7')) #operate
#print(port_request('ttyS1')) #operate
#print(ch2_results('ttyS1')) #operate
#cont_if2_measure('1')
#print(hw_reset('ttyS1'))
