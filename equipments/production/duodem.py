import time
import serial
from equipments import duodem_phy
from equipments.equipment_base import kernel
from equipments import duodem_functions
import time
from app.measurements.base import app
import numpy as np
import binascii
import struct
import datetime
import multiprocessing
from app.exceptions import CommunicationError

import threading
from threading import Thread, Event
import math
from equipments.production import esmb_urh, antenna_rotator, miki_selector
from equipments.equipment_base import *
import sys
import queue

current_kernel = app.kernel()

# TODO serial port start by program!!!!!
my_duodem = app.kernel().service('duodem_phy')


class Timeout():
    """Timeout class using ALARM signal."""

    class Timeout(Exception):
        pass

    def __init__(self, sec):
        print('initialize tmo:' + str(sec))

        self.sec = sec

    def __enter__(self):
        print('enter into proc')
        time.sleep(self.sec)
        return 0

    def __exit__(self, *args):
        print('exit from proc')
        return args

    def raise_timeout(self, *args):
        raise Timeout.Timeout()


class counter_2():
    validation = False

    def counter(self, sleep_time):
        print('get into counter')
        time.sleep(sleep_time)
        print('finish counter')
        if self.validation == True:
            return 0
        else:
            raise Timeout.Timeout()


@kernel.service_decorator('duodem_eq')
class EquipmentDuodem(Equipment):
    saying = 'none'

    inputval = 'none'
    decoded_rds = 'none'
    decoded_ps = 'none'
    max_index = 'none'
    pilot_index = 'none'
    rds_index = 'none'
    mpx_fast_avg = 'none'
    mpx_itu_avg = 'none'
    ready = Event()
    last_max_index = 'none'
    pi_bytes = 'none'

    class ExcThread(threading.Thread):  # it should be the counter class
        # print('get into counter')
        validator = False
        tmo_indicator = False

        def __init__(self, bucket):
            threading.Thread.__init__(self)
            self.bucket = bucket

        def run(self):
            time.sleep(30)  # set tmo
            try:
                # print('exc occured here:' + str(self.validator))
                if self.validator == True:
                    # print('close cnt')
                    self.tmo_indicator = False
                    # print('tmo has set to:' + str(self.tmo_indicator))
                    return 0
                    # TODO close branch

                else:
                    self.tmo_indicator = True
                    # print('tmo has set to:' + str(self.tmo_indicator))
                    return 0
                    # raise Exception('An error occured here.')
            except Exception:
                self.bucket.put(sys.exc_info())

    def config(self, parameters):
        # port=parameters['port_duodem_f']
        interval = parameters['interval']
        period = parameters['period']
        ch1_mod = parameters['ch1_mod_f']
        wbfm_noise_dam = parameters['wbfm_noise_dam_f']
        nbfm_noise_dam = parameters['nbfm_noise_dam_f']
        nbfm_vol = parameters['nbfm_vol_f']
        ch2_meas_mod = parameters['ch2_meas_mod_f']
        rot_req = (parameters['rot_req_f'])

        # operation_mode=parameters['operation_mode_f']
        operation_mode = 'ch2_data'
        # ESMB parameters

        # print('act config params:'+str(period)+str(ch1_mod)+','+str(wbfm_noise_dam)+','+str(nbfm_noise_dam)+','+str(nbfm_vol)+','+str(ch2_meas_mod)+',')
        # we use here the configuration method, if it is write- listen type,
        # the query type required immediately read so not need to config that
        # here we can config the basic parameters which are above, and we can issue the services if that is neccessary
        # esmb_module=esmb_urh.EquipmentEsmbURH.config
        # esmb_module(Eq, parameters)

        self.esmb_module = esmb_urh.EquipmentEsmbURH()
        self.esmb_module.config(parameters)
        time.sleep(0.5)

        # miki_module=miki_selector.EquipmentMikiSELECTOR()
        # miki_module.config(parameters)

        time.sleep(float(parameters['meas_time_f'])/1000) #transform to sec

        '''
        if rot_req==True:
            rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
            rotator_module.config(parameters)
        
        #TODO handle configuration functions, neccessary for every scheduled measures
        duodem_functions.ch1_mod_sel(1, ch1_mod)
        duodem_functions.wbfm_noise_dam_set(1, wbfm_noise_dam)
        duodem_functions.nbfm_noise_dam_set(1, nbfm_noise_dam)
        duodem_functions.vol_set(1, nbfm_vol)


        # TODO handle write-listen functions
        if operation_mode=='cont_if1':
            duodem_functions.cont_if2_measure(1)
        if operation_mode=='cont_ch2_meas':
            duodem_functions.ch2_status(1) #this is the ch2 's status, cont if2 request
        if operation_mode=='cont_ch1_meas':
            duodem_functions.ch1_status(1) #this is the ch1 's status, cont if2 request
        '''

        print("emb_urh config finished")

    def measure(self, parameters):
        counter=1

        itu_calc_max=[]
        index_calc_max=[]

        my_duodem = app.kernel().service('duodem_phy')
        # print('doudem during measure')

        my_duodem.serial_enable = True
        port = str(parameters['port_duodem_f'])
        port = ('/dev/ttyS7')  # TODO later get from db
        duodem_functions.duodem_process_start(port)  # this starts the actual duodem process

        interval = int(parameters["interval"])
        period = int(parameters["period"])

        duod = EquipmentDuodem()
        spect = Spectrum_evaluate()  # it neccessary to call directly the service need to be operate separately
        # temp = temperature_evaluate()
        distr = peak_index_distribution()
        ch1_st = ch1_status()
        ch2_st = ch2_status()
        # operation_mode=parameters['operation_mode_f']
        operation_mode = 'ch2_data'

        # duodem_functions.hw_reset(port)
        # time.sleep(10)
        # self.esmb_module.duod_meas(parameters).Popen
        thread = threading.Thread(target=self.esmb_module.duod_meas, args=[parameters])
        thread.start()
        # duodem_functions.hw_reset(port)
        # time.sleep(10)
        print('thread end prog cont running')
        # subprocess.Popen(self.esmb_module.duod_meas(parameters), 1)
        duodem_functions.if2_restart(port)
        time.sleep(2)
        duodem_functions.cont_if2_measure(port)
        #duodem_functions.triggered_if2_measure(100, 120,port)

        # TODO these functions are query functions, we do not registered it, because we need to read the response immediately
        my_duodem.on("speakEvent", spect.speak)  # not need to wait for interrupt
        # my_duodem.on("speakEvent", temp.calc_temp)  # register the rds callback
        my_duodem.on("speakEvent", distr.calc_distr)  # register the rds callback

        # TODO this two function need to be registered, these functions write -listen functions
        my_duodem.on("speakEvent", ch1_st.calc_ch1_status)  # register the rds callback

        start = time.time()

        my_duodem.on("speakEvent", duod.calc_ch2_status)  # register the rds callback
        self.ready.clear()

        bucket = queue.Queue()
        thread_obj = self.ExcThread(bucket)
        thread_obj.start()
        start = time.time()

        while 1:
            # time.sleep(1) #instead of this we should apply a waiting time
            before_waiting = time.time()

            try:
                bucket = queue.Queue()
                thread_obj = self.ExcThread(bucket)  # here calling the function
                thread_obj.start()
                exc = bucket.get(block=False)
                # print('execution')
            except queue.Empty:
                # print('que is empty')
                pass
            else:
                exc_type, exc_obj, exc_trace = exc
                # deal with the exception
                # print(exc_type, exc_obj)
                # print(exc_trace)

            if thread_obj.isAlive():
                thread_obj.join(0.1)
            else:

                thread_obj.join(0.1)

            # print('objet is alive:' + str(thread_obj.is_alive()))
            if thread_obj.isAlive():
                # here do the function

                print('begin to wait in duod:')

                #TODO assert a tmo, use multiprocessing

                '''
                tmo_duod=multiprocessing.Process(target=self.ready.wait)
                tmo_duod.start()
                tmo_duod.join(10)

        
                if tmo_duod.is_alive():
                    print('tmo occured')
                    tmo_duod.terminate()
                    tmo_duod.join()
                '''


                wait_stat=self.ready.wait(timeout=20)
                if wait_stat==False:

                    raise CommunicationError


                print('wait stat:'+str(wait_stat))
                # print('wait for data:' + str(time.time() - before_waiting))
                # time.sleep(0.2)
                # print('current duodem inputval:'+str(duod.inputval))

                esmb_val = self.esmb_module.measurement
                esmb_freq = self.esmb_module.offset_freq
                att_stat = self.esmb_module.att_stat
                real_frequency = self.esmb_module.real_frequency
                offs_freq = self.esmb_module.offset_freq

                act_time = time.time()
                if duod.saying != None:

                    app.kernel().service('duodem').cnt = counter
                    #print('duod.mpx_fast_avg:'+str(duod.mpx_fast_avg))
                    #print('duod.mpx_itu_avg:' + str(duod.mpx_itu_avg))
                    if datetime.datetime.now().timestamp() - start < int(parameters['interval']):

                        index_calc_max.append(duod.max_index)
                        itu_calc_max.append(duod.mpx_itu_avg)

                        yield dict(
                            time=act_time,
                            result=duod.inputval,
                            decoded_rds=str(duod.decoded_rds),
                            decoded_ps=str(duod.decoded_ps),
                            max_index=duod.max_index,
                            pilot_index=duod.pilot_index,
                            rds_index=duod.rds_index,
                            mpx_fast_avg=duod.mpx_fast_avg,
                            mpx_itu_avg=duod.mpx_itu_avg,
                            last_max_index=duod.last_max_index,
                            pi_bytes=str(duod.pi_bytes),
                            start_for_chart=start,
                            act_for_chart=act_time,
                            esmb_level=esmb_val,
                            esmb_freq=esmb_freq,
                            att_stat=att_stat,
                            real_frequency=real_frequency,
                            calc_over=duod.calculated_overflow,
                            offs_freq=offs_freq,
                            itu_calc_max=None,
                            index_calc_max=None,
                        )
                        counter += 1
                    else:
                        yield dict(
                            time=act_time,
                            result=duod.inputval,
                            decoded_rds=str(duod.decoded_rds),
                            decoded_ps=str(duod.decoded_ps),
                            max_index=duod.max_index,
                            pilot_index=duod.pilot_index,
                            rds_index=duod.rds_index,
                            mpx_fast_avg=duod.mpx_fast_avg,
                            mpx_itu_avg=duod.mpx_itu_avg,
                            last_max_index=duod.last_max_index,
                            pi_bytes=str(duod.pi_bytes),
                            start_for_chart=start,
                            act_for_chart=act_time,
                            esmb_level=esmb_val,
                            esmb_freq=esmb_freq,
                            att_stat=att_stat,
                            real_frequency=real_frequency,
                            calc_over=duod.calculated_overflow,
                            offs_freq=offs_freq,
                            itu_calc_max=max(itu_calc_max),
                            index_calc_max=max(index_calc_max),
                        )
                        break

                else:
                    # yield dict(time=act_time, inputval=0, decoded_rds=0, decoded_ps=0, max_index=0, pilot_index=0, rds_index=0, mpx_fast_avg=0, mpx_itu_avg=0  , last_max_index=0, pi_bytes=0 )
                    current_kernel.app.logger.info('narda setup spect: wrong frame from phy')

                self.ready.clear()
                #duodem_functions.triggered_if2_measure(100, 120, port)
                duodem_functions.cont_if2_measure(port)
                thread_obj.validator = True
                # TODO deactivate timer




            if thread_obj.tmo_indicator == True:
                break
            else:
                # print('break')
                continue

        # print("time is over finished the process")
        my_duodem.serial_enable = False
        # TODO we should make only one instance
        # TODO if it close connection port!!!!!!!!!!!!!!!!!!!!!!!



    def calc_temp(self):
        data = my_duodem.m
        # this service require to observe 0x04 char, if not we run this process but do nothing
        if data[7] == 4:

            # print("valid data to calculate spectrum params")

            spectr_data = my_duodem.m

            spectr_deframed = duodem_phy.duodem.deframing(1, spectr_data)

            # print('distribution deframed in temp:' + str(spectr_deframed))
            i = 0

            status_bits = ''
            temp_data = ''
            while (1):
                try:
                    act_char = bytes([spectr_deframed[i]])
                    act_char = int(act_char[0])

                    if i >= 5 and i <= 181:
                        if i == 5:
                            spectrum = act_char
                            temp_data = ("{0:{fill}8b}".format(int(act_char), fill='0'))

                        else:
                            spectrum = spectrum + act_char
                            temp_data = temp_data + ',' + ("{0:{fill}8b}".format(int(act_char), fill='0'))



                except IndexError:
                    break

                i = i + 1

            # temp calculation
            # print('row temp'+str(temp_data))
            spl_temp_data = temp_data.split(',')
            msb = spl_temp_data[0]

            lsb = spl_temp_data[1]

            temp_world = str(msb) + str(lsb)
            # print(msb)  # neglect the out of usage bits
            # print(lsb)  # neglecz the sign

            temp_final = ''
            i = 0
            while (i < 11):
                temp_final = temp_final + temp_world[i]
                i = i + 1
            # print("tamp red:" + str(temp_final))

            temp_final = (int(temp_final, 2)) * 0.125

            # print('temp final:' + str(temp_final))
            result = temp_final

        else:

            result = 'None'

        # print('temp:'+str(result))

    def calc_ch2_status(self):
        # we need process here all of the data which incuded in the channel:
        # RDS data
        # input level, amplifier level,
        # last index, max index, pilot index
        # MPX values
        # part of the ch2 spectrum (16 byte)

        data = (my_duodem.m)
        # print(data[0])

        status = duodem_phy.duodem.deframing(1, data)

        try:
            data_phy = data[7]
        except IndexError:
            data_phy = 255

        if data_phy == 37 and status != 'wrong data':

            current_kernel.app.logger.info('valid data to calc ch2')

            ch1_data = my_duodem.m

            ch1_deframed = duodem_phy.duodem.deframing(1, ch1_data)
            # print('ch1 deframed data:' + str(ch1_deframed))
            i = 0
            # sort data by indicies
            status_bits = ''
            while (1):
                try:
                    act_char = bytes([ch1_deframed[i]])

                    if i == 5:
                        stats = (act_char)
                        # print('status:' + str(act_char))
                    if i == 8:
                        rds_length = (act_char)
                    if i >= 9 and i <= 12:
                        if i == 9:
                            inputval = act_char
                        else:
                            inputval = inputval + act_char
                    if i >= 13 and i <= 16:
                        if i == 13:
                            amplifier = act_char
                        else:
                            amplifier = amplifier + act_char
                    if i >= 17 and i <= 20:
                        if i == 17:
                            last_max_index = act_char
                        else:
                            last_max_index = last_max_index + act_char
                    if i >= 21 and i <= 24:
                        if i == 21:
                            max_index = act_char
                        else:
                            max_index = max_index + act_char
                    if i >= 25 and i <= 28:
                        if i == 25:
                            mpx_fast_avg = act_char
                        else:
                            mpx_fast_avg = mpx_fast_avg + act_char
                    if i >= 29 and i <= 32:
                        if i == 29:
                            mpx_itu_avg = act_char
                        else:
                            mpx_itu_avg = mpx_itu_avg + act_char
                    if i >= 33 and i <= 36:
                        if i == 33:
                            mpx_max = act_char
                        else:
                            mpx_max = mpx_max + act_char
                    if i >= 37 and i <= 40:
                        # in kHz
                        if i == 37:
                            pilot_index = act_char
                        else:
                            pilot_index = pilot_index + act_char
                    if i >= 41 and i <= 44:
                        # in kHz
                        if i == 41:
                            rds_index = act_char
                        else:
                            rds_index = rds_index + act_char
                    if i >= 45 and i <= 48:
                        if i == 45:
                            max_index_fault = act_char
                        else:
                            max_index_fault = max_index_fault + act_char
                    if i == 49:
                        current_fault = act_char
                    if i == 50:
                        calculated_fault = act_char
                    if i == 51:
                        not_used_1 = act_char
                    if i == 52:
                        not_used_2 = act_char

                    if i >= 53 and i <= 56:
                        if i == 53:
                            dev_informations = act_char
                        else:
                            dev_informations = dev_informations + act_char
                    if i >= 57 and i <= 60:
                        # do not calc it as a 32 bit num
                        if i == 57:
                            window_index = act_char
                        else:
                            window_index = window_index + act_char
                    if i >= 61 and i <= 76:
                        # spectrum data it required other type processing
                        if i == 61:
                            spectrum_part = act_char
                        else:
                            spectrum_part = spectrum_part + act_char
                    # TODO wrong values come from here
                    if i >= 77 and i <= 80:
                        if i == 77:
                            index_over_rate = act_char
                        else:
                            index_over_rate = index_over_rate + act_char
                    if i >= 81 and i <= 84:
                        if i == 81:
                            no_indexs_over_limit = act_char
                        else:
                            no_indexs_over_limit = no_indexs_over_limit + act_char
                    if i == 85:
                        rds_data_len = act_char
                    if i >= 86 and i <= 87:
                        if i == 86:
                            pi_bytes = act_char
                        else:
                            pi_bytes = pi_bytes + act_char
                    if i >= 88 and i <= 95:
                        if i == 88:
                            decoded_ps = act_char
                        else:
                            decoded_ps = decoded_ps + act_char
                    if i == 96:
                        decoded_rds = act_char
                    if i == 97:
                        rds_quality = act_char
                    if i >= 98 and i <= 99:
                        if i == 98:
                            received_rds_blocks = act_char
                        else:
                            received_rds_blocks = received_rds_blocks + act_char
                    if i >= 100 and i <= 101:
                        if i == 100:
                            rds_fault_block = act_char
                        else:
                            rds_fault_block = rds_fault_block + act_char

                except IndexError:

                    break

                i = i + 1

            # calculation of the input level and amplifier

            # print('spect in hex:' + str(spectrum_part))

            # amplifier=np.float32((amplifier))

            print('CURR raw inputval:'+str(inputval))

            inputval = struct.unpack('>f', inputval)  # decode the ieee 754 32 bit floating number
            amplifier = struct.unpack('>f', amplifier)  # decode the ieee 754 32 bit floating number
            last_max_index = struct.unpack('>f', last_max_index)  # decode the ieee 754 32 bit floating number
            # print('last max index:'+str(last_max_index))
            max_index = struct.unpack('>f', max_index)  # decode the ieee 754 32 bit floating number
            mpx_fast_avg = struct.unpack('>f', mpx_fast_avg)  # decode the ieee 754 32 bit floating number
            mpx_itu_avg = struct.unpack('>f', mpx_itu_avg)  # decode the ieee 754 32 bit floating number
            mpx_max = struct.unpack('>f', mpx_max)  # decode the ieee 754 32 bit floating number
            pilot_index = struct.unpack('>f', pilot_index)  # decode the ieee 754 32 bit floating number
            rds_index = struct.unpack('>f', rds_index)  # decode the ieee 754 32 bit floating number
            max_index_fault = struct.unpack('>f', max_index_fault)  # decode the ieee 754 32 bit floating number
            index_over_rate = struct.unpack('>f', index_over_rate)  # decode the ieee 754 32 bit floating number
            no_indexs_over_limit = struct.unpack('>f',
                                                 no_indexs_over_limit)  # decode the ieee 754 32 bit floating number
            print('required for over calc:' + str(index_over_rate) + 'no ver:' + str(no_indexs_over_limit))

            if float(no_indexs_over_limit[0]) > 0:
                calculated_overflow = float(no_indexs_over_limit[0]) / (float(index_over_rate[0]) * 38400) * 1000000
            else:
                calculated_overflow = 0

            print('calculated overflow:' + str(calculated_overflow))
            # print('window indices:'+str(window_index))

            result = 'Input level:' + str(inputval) + 'dBuV,' + 'Amplifier value:' + str(
                amplifier) + 'dB,' + 'Last max index:' + str(last_max_index) + 'kHz,' + 'Max index:' + str(
                max_index) + 'kHz,' + 'MPX fast value:' + str(mpx_fast_avg) + 'Ratio,' + 'MPX ITU value' + str(
                mpx_itu_avg) + 'Ratio,' + 'MPX max' + str(mpx_max) + 'Ratio,' + 'Pilot index:' + str(
                pilot_index) + 'kHz,' + 'RDS index:' + str(rds_index) + 'kHz,' + 'MAX index fault:' + str(
                max_index_fault) + 'Ratio,' + 'NO of over limit:' + str(
                no_indexs_over_limit) + 'Ratio,' + 'index over :' + str(
                index_over_rate) + 'Ratio,' + 'PEAK window indexs:' + str(window_index) + 'kHz,' + 'Decode ps:' + str(
                decoded_ps) + ', Decoded rds status:' + str(decoded_rds) + ', RDS quality:' + str(
                rds_quality) + ', RDS blocks:' + str(received_rds_blocks) + ', Fault RDS blocks:' + str(rds_fault_block)

            start_time = time.time()



            self.saying = result
            # select the required values
            self.inputval = (inputval[0])
            self.calculated_overflow = calculated_overflow

            self.decoded_rds = decoded_rds
            self.decoded_ps = decoded_ps
            self.max_index = max_index[0]
            self.pilot_index = pilot_index[0]
            self.rds_index = rds_index[0]
            # mpx calculation
            try:
                self.mpx_fast_avg = 10 * math.log10((float(mpx_fast_avg[0]) / 1.0))
                self.mpx_itu_avg = 10 * math.log10((float(mpx_itu_avg[0]) / 1.0))
            except ValueError:
                self.mpx_fast_avg = 0
                self.mpx_itu_avg = 0
            self.last_max_index = last_max_index[0]
            self.pi_bytes = pi_bytes

        else:

            #self.index_calc_max=None
            #self.itu_calc_max=None
            self.saying = None
            # select the required values
            self.inputval = None

            self.decoded_rds = None
            self.decoded_ps = None
            self.max_index = None
            self.pilot_index = None
            self.rds_index = None
            # mpx calculation
            self.mpx_fast_avg = None
            self.mpx_itu_avg = None
            self.last_max_index = None
            self.pi_bytes = None

        self.ready.set()


class EventSystem(object):

    # Imagine this is a Base class provided by some library (e.g. SocketIO)

    def __init__(self):
        self.eventListeners = {}

    def on(self, event, func):
        if event in self.eventListeners:
            self.eventListeners[event].append(func)
        else:
            # make a list w/ our function so we can have an arbitrary number of callbacks
            self.eventListeners[event] = [func]

    def trigger(self, event):
        if event in self.eventListeners:
            for fn in self.eventListeners[event]:
                fn()


class Spectrum_evaluate(object):
    # this is the individual spectrum
    # it is available only to the ch2
    # observe x61 char, after it forwarded by 176 char
    def __init__(self):
        self.saying = "Packet received try to make a spectrum"

    def speak(self):
        # this function make the spectrum
        current_kernel.app.logger.info(self.saying)
        current_kernel.app.logger.info(my_duodem.m)
        current_kernel.app.logger.info(my_duodem.pole)


class temperature_evaluate(object):
    # after x04 it forwarded by 2 byte
    def __init__(self):
        self.saying = "Packet received try to make a temp"

    def calc_temp(self):
        data = my_duodem.m
        # this service require to observe 0x04 char, if not we run this process but do nothing
        if data[7] == 4:

            # print("valid data to calculate spectrum params")
            current_kernel.app.logger.info("valid data to calculate spectrum params")

            spectr_data = my_duodem.m

            spectr_deframed = duodem_phy.duodem.deframing(1, spectr_data)

            # print('distribution deframed:' + str(spectr_deframed))
            i = 0

            status_bits = ''
            temp_data = ''
            while (1):
                try:
                    try:
                        act_char = bytes([spectr_deframed[i]])
                        act_char = int(act_char[0])
                    except:
                        act_char = 255

                    if i >= 5 and i <= 181:
                        if i == 5:
                            spectrum = act_char
                            temp_data = ("{0:{fill}8b}".format(int(act_char), fill='0'))

                        else:
                            spectrum = spectrum + act_char
                            temp_data = temp_data + ',' + ("{0:{fill}8b}".format(int(act_char), fill='0'))



                except IndexError:
                    break

                i = i + 1

            # temp calculation
            # print('row temp'+str(temp_data))
            spl_temp_data = temp_data.split(',')
            msb = spl_temp_data[0]

            lsb = spl_temp_data[1]

            temp_world = str(msb) + str(lsb)
            # print(msb)  # neglect the out of usage bits
            # print(lsb)  # neglecz the sign

            temp_final = ''
            i = 0
            while (i < 11):
                temp_final = temp_final + temp_world[i]
                i = i + 1
            # print("tamp red:" + str(temp_final))

            temp_final = (int(temp_final, 2)) * 0.125

            # print('temp final:' + str(temp_final))
            result = temp_final

        else:

            result = 'None'

        return result


class peak_index_distribution(object):
    # observe the x60 char, after this char forward by 65 bytes
    # this distribution respect to the  ITU R-SM.128 recommandation
    # this function required an immediate read
    def __init__(self):
        self.saying = "Packet received try to make a distribution"

    def calc_distr(self):
        data = (my_duodem.m)
        # print(data[0])
        try:
            data_val = data[7]
        except:
            data_val = 255

        if data_val == 96:

            # print("valid data to calculate distribution params")

            distr_data = my_duodem.m

            distr_deframed = duodem_phy.duodem.deframing(1, distr_data)

            # print('distribution deframed in distribution calc:' + str(distr_deframed))
            i = 0
            flag = 0
            temp_data = ''
            status_bits = ''
            while (1):
                try:
                    # TODO if distr_deframed=='wrong data':
                    # TODO break or restart
                    try:
                        err_stat = False
                        act_char = bytes([distr_deframed[i]])
                    except:
                        err_stat = True
                        break
                    if i == 5:
                        par_index = (act_char)
                    if i >= 6 and i <= 9:
                        if i == 6:
                            index_occurance_number = act_char

                        else:
                            index_occurance_number = index_occurance_number + act_char
                    # repeat 15 times....


                except IndexError:
                    break

                i = i + 1
            if err_stat == False:
                result = str(par_index) + 'None,' + str(index_occurance_number) + 'None'
            else:
                result = 'None'
        else:

            result = 'None'

        # print(result)

        return result


class ch1_status(object):
    def __init__(self):
        self.saying = "Packet received try to make a distribution"

    def calc_ch1_status(self):
        # we need to decode all data here respect to ch1
        # status leds
        # ch1 input level
        # ch1 input amplifiers

        data = (my_duodem.m)
        # print(data[0])
        try:
            data_phy = data[7]
        except:
            data_phy = 255
        if data_phy == 38:

            # print("valid data to calculate ch1 params")

            ch1_data = my_duodem.m

            ch1_deframed = duodem_phy.duodem.deframing(1, ch1_data)

            # print('sch1 deframed in ch1 stat:' + str(ch1_deframed))
            i = 0

            status_bits = ''
            while (1):

                try:
                    try:
                        error_stat = False
                        act_char = bytes([ch1_deframed[i]])
                    except:
                        error_stat = True
                        break
                    if i == 5:
                        stats = (act_char)
                    if i >= 9 and i <= 12:
                        if i == 9:
                            inputval = act_char
                        else:
                            inputval = inputval + act_char
                    if i >= 13 and i <= 16:
                        if i == 13:
                            amplifier = act_char
                        else:
                            amplifier = amplifier + act_char
                    if i == 20:
                        status_bits = str(act_char)




                except IndexError:
                    error_stat = True
                    break

                i = i + 1

            # calculation of the input level and amplifier

            if error_stat == False:

                # print('inp val in hex:' + str(inputval))
                # print('ampl in hex:' + str(amplifier))

                # amplifier=np.float32((amplifier))

                inputval = struct.unpack('>f', inputval)  # decode the ieee 754 32 bit floating number

                amplifier = struct.unpack('>f', amplifier)  # decode the ieee 754 32 bit floating number
                # print('direct result:' + str(amplifier))
                # print('direct res inp val:' + str(inputval))

                # print('ch1 status:' + str(stats))
                # print('ch1 status indicator bits:' + str(status_bits))

                result = str(inputval) + 'dBuV,' + str(amplifier) + 'dB'
            else:
                result = 'None'
        else:

            result = 'None'

        # print(result)

        return result


@kernel.service_decorator('duodem_measure')
class ch2_status(object):
    # here we neccessary to process the ch2's spectrum
    def __init__(self):
        self.saying = "Packet received try to make a distribution"

    def calc_ch2_status(self):
        # we need process here all of the data which incuded in the channel:
        # RDS data
        # input level, amplifier level,
        # last index, max index, pilot index
        # MPX values
        # part of the ch2 spectrum (16 byte)

        data = (my_duodem.m)
        # print(data[0])

        if data[7] == 37:

            # print("valid data to calculate ch2 params")

            ch1_data = my_duodem.m

            ch1_deframed = duodem_phy.duodem.deframing(1, ch1_data)

            # print('sch1 deframed in ch2 stat:' + str(ch1_deframed))
            i = 0
            # sort data by indicies
            status_bits = ''
            # ch1_deframed!='wrong data'

            while (1):
                try:
                    act_char = bytes([ch1_deframed[i]])

                    if i == 5:
                        stats = (act_char)
                        # print('status:' + str(act_char))
                    if i == 8:
                        rds_length = (act_char)
                    if i >= 9 and i <= 12:
                        if i == 9:
                            inputval = act_char
                        else:
                            inputval = inputval + act_char
                    if i >= 13 and i <= 16:
                        if i == 13:
                            amplifier = act_char
                        else:
                            amplifier = amplifier + act_char
                    if i >= 17 and i <= 20:
                        if i == 17:
                            last_max_index = act_char
                        else:
                            last_max_index = last_max_index + act_char
                    if i >= 21 and i <= 24:
                        if i == 21:
                            max_index = act_char
                        else:
                            max_index = max_index + act_char
                    if i >= 25 and i <= 28:
                        if i == 25:
                            mpx_fast_avg = act_char
                        else:
                            mpx_fast_avg = mpx_fast_avg + act_char
                    if i >= 29 and i <= 32:
                        if i == 29:
                            mpx_itu_avg = act_char
                        else:
                            mpx_itu_avg = mpx_itu_avg + act_char
                    if i >= 33 and i <= 36:
                        if i == 33:
                            mpx_max = act_char
                        else:
                            mpx_max = mpx_max + act_char
                    if i >= 37 and i <= 40:
                        # in kHz
                        if i == 37:
                            pilot_index = act_char
                        else:
                            pilot_index = pilot_index + act_char
                    if i >= 41 and i <= 44:
                        # in kHz
                        if i == 41:
                            rds_index = act_char
                        else:
                            rds_index = rds_index + act_char
                    if i >= 45 and i <= 48:
                        if i == 45:
                            max_index_fault = act_char
                        else:
                            max_index_fault = max_index_fault + act_char
                    if i == 49:
                        current_fault = act_char
                    if i == 50:
                        calculated_fault = act_char
                    if i == 51:
                        not_used_1 = act_char
                    if i == 52:
                        not_used_2 = act_char

                    if i >= 53 and i <= 56:
                        if i == 53:
                            dev_informations = act_char
                        else:
                            dev_informations = dev_informations + act_char
                    if i >= 57 and i <= 60:
                        # do not calc it as a 32 bit num
                        if i == 57:
                            window_index = act_char
                        else:
                            window_index = window_index + act_char
                    if i >= 61 and i <= 76:
                        # spectrum data it required other type processing
                        if i == 61:
                            spectrum_part = act_char
                        else:
                            spectrum_part = spectrum_part + act_char
                    # TODO wrong values come from here
                    if i >= 77 and i <= 80:
                        if i == 77:
                            index_over_rate = act_char
                        else:
                            index_over_rate = index_over_rate + act_char
                    if i >= 81 and i <= 84:
                        if i == 81:
                            no_indexs_over_limit = act_char
                        else:
                            no_indexs_over_limit = no_indexs_over_limit + act_char
                    if i == 85:
                        rds_data_len = act_char
                    if i >= 86 and i <= 87:
                        if i == 86:
                            pi_bytes = act_char
                        else:
                            pi_bytes = pi_bytes + act_char
                    if i >= 88 and i <= 95:
                        if i == 88:
                            decoded_ps = act_char
                        else:
                            decoded_ps = decoded_ps + act_char
                    if i == 96:
                        decoded_rds = act_char
                    if i == 97:
                        rds_quality = act_char
                    if i >= 98 and i <= 99:
                        if i == 98:
                            received_rds_blocks = act_char
                        else:
                            received_rds_blocks = received_rds_blocks + act_char
                    if i >= 100 and i <= 101:
                        if i == 100:
                            rds_fault_block = act_char
                        else:
                            rds_fault_block = rds_fault_block + act_char

                except IndexError:

                    break

                i = i + 1

            # calculation of the input level and amplifier

            # print('inp val in hex:' + str(inputval))
            # print('ampl in hex:' + str(amplifier))
            # print('spect in hex:' + str(spectrum_part))

            # amplifier=np.float32((amplifier))

            inputval = struct.unpack('>f', inputval)  # decode the ieee 754 32 bit floating number
            amplifier = struct.unpack('>f', amplifier)  # decode the ieee 754 32 bit floating number
            last_max_index = struct.unpack('>f', last_max_index)  # decode the ieee 754 32 bit floating number
            max_index = struct.unpack('>f', max_index)  # decode the ieee 754 32 bit floating number
            mpx_fast_avg = struct.unpack('>f', mpx_fast_avg)  # decode the ieee 754 32 bit floating number
            mpx_itu_avg = struct.unpack('>f', mpx_itu_avg)  # decode the ieee 754 32 bit floating number
            mpx_max = struct.unpack('>f', mpx_max)  # decode the ieee 754 32 bit floating number
            pilot_index = struct.unpack('>f', pilot_index)  # decode the ieee 754 32 bit floating number
            rds_index = struct.unpack('>f', rds_index)  # decode the ieee 754 32 bit floating number
            max_index_fault = struct.unpack('>f', max_index_fault)  # decode the ieee 754 32 bit floating number
            index_over_rate = struct.unpack('>f', index_over_rate)  # decode the ieee 754 32 bit floating number
            no_indexs_over_limit = struct.unpack('>f',
                                                 no_indexs_over_limit)  # decode the ieee 754 32 bit floating number

            # print('window indices:'+str(window_index))

            result = 'Input level:' + str(inputval) + 'dBuV,' + 'Amplifier value:' + str(
                amplifier) + 'dB,' + 'Last max index:' + str(last_max_index) + 'kHz,' + 'Max index:' + str(
                max_index) + 'kHz,' + 'MPX fast value:' + str(mpx_fast_avg) + 'Ratio,' + 'MPX ITU value' + str(
                mpx_itu_avg) + 'Ratio,' + 'MPX max' + str(mpx_max) + 'Ratio,' + 'Pilot index:' + str(
                pilot_index) + 'kHz,' + 'RDS index:' + str(rds_index) + 'kHz,' + 'MAX index fault:' + str(
                max_index_fault) + 'Ratio,' + 'NO of over limit:' + str(
                no_indexs_over_limit) + 'Ratio,' + 'index over :' + str(
                index_over_rate) + 'Ratio,' + 'PEAK window indexs:' + str(window_index) + 'kHz,' + 'Decode ps:' + str(
                decoded_ps) + ', Decoded rds status:' + str(decoded_rds) + ', RDS quality:' + str(
                rds_quality) + ', RDS blocks:' + str(received_rds_blocks) + ', Fault RDS blocks:' + str(rds_fault_block)

            start_time = time.time()

            spectrum = '20'

        else:
            spectrum = 'None'

            start_time = time.time()

        self.saying = spectrum

        # print('current result:' + str(self.saying))

        # yield dict(time=start_time, results=spectrum)


'''

spect = Spectrum_evaluate()  # it neccessary to call directly the service need to be operate separately

temp = temperature_evaluate()
distr = peak_index_distribution()
ch1_st = ch1_status()
ch2_st = ch2_status()



# TODO handle query based functions
#TODO which start/issue the spektrum measurement
#duodem_functions.cont_if2_measure(1)
#TODO first we need observe the triggered stream after that we need observe the spect result


#duodem_functions.triggered_if2_measure(1,1,1)

duodem_functions.cont_if2_measure(1)
#time.sleep(15)triggered_if2_measure
#duodem_functions.triggered_if2_measure(1,1,1)
#duodem_functions.distribution(1)
#duodem_functions.spectrum_request(1)

#duodem_functions.spectrum_request(1) #in these functions we neccessary to read directly without interupt
# duodem_functions.temperature_request(1)
#duodem_functions.spectrum_request(1)  # in these functions we neccessary to read directly without interupt

print("launched the if process")
my_duodem = app.kernel().service('duodem_phy.duodem')

# TODO these functions are query functions, we do not registered it, because we need to read the response immediately
my_duodem.on("speakEvent", spect.speak)  # not need to wait for interrupt
my_duodem.on("speakEvent", temp.calc_temp)  # register the rds callback
my_duodem.on("speakEvent", distr.calc_distr)  # register the rds callback

# TODO this two function need to be registered, these functions write -listen functions
my_duodem.on("speakEvent", ch1_st.calc_ch1_status)  # register the rds callback
my_duodem.on("speakEvent", ch2_st.calc_ch2_status)  # register the rds callback

#duodem_functions.spectrum_request(1)

time.sleep(20)  # here we need put the measure time

print("finished the proc")

'''
