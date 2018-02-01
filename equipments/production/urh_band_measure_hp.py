from equipments.equipment_base import *
import time
import sys
import jsonpickle
import calendar


@kernel.service_decorator('urh_band_measure_hp_eq')
class EquipmentURHBandMeasureHP(Equipment):

    def config(self, parameters):

        print('hp actual parameters:' + str(parameters))

        self.check_parameters(["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f", "ref_level_f",
                                "tracemode_f", "inp_att_f", "sweep_time"], parameters)



        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        gpib_addr = str(parameters['gpib_addr_f'])
        mode = (parameters['tracemode_f'])
        inp_att = str(parameters['inp_att_f'])
        print('sweep_from_lab'+str((parameters['sweep_time'])))

        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])



        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n', read_termination='\n')
        self.instance.timeout=2000000

        print('query instance')
        print(self.query_instance('FA?'))
        print(self.query_instance('ST?'))
        print(self.query_instance('TRA?'))
        print(self.query_instance('MKA?'))



        start_freq = start_freq / 1000  # start freq in kHz
        if start_freq < 1000:
            self.write_instance('FA ' + str(start_freq) + ' KHZ')
        else:
            self.write_instance('FA ' + str(start_freq / 1000) + ' MHZ')





        stop_freq = stop_freq / 1000  # stop freq in kHz
        if stop_freq < 1000:
            self.write_instance('FB ' + str(stop_freq) + ' KHZ')
        else:
            self.write_instance('FB ' + str(stop_freq / 1000) + ' MHZ')

        if resolution < 1000:
            self.write_instance('RB ' + str(resolution) + ' HZ')
        else:
            self.write_instance('RB ' + str(resolution / 1000) + ' KHZ')

        self.write_instance('VBR ' + vbw_rbw)



        if inp_att != "-1":
            self.write_instance('AT ' + inp_att)
        else:
            self.write_instance('AT AUTO')


        time.sleep(0.5)  # kell?

        print('hp reference level'+str(reference_level))

        self.write_instance('RL ' + reference_level)
        self.write_instance('DET ' + det)



        if mode == "MH":
            self.write_instance('MXMH TRA')
        else:
            self.write_instance('CLRW TRA')

        self.write_instance('MEASOFF')

        buff = (self.query_instance('TRA?'))

        print('eredmeny'+str(buff))



        # time.sleep(5)  # this delay is neccesary to restart the sweeping measure method

        self.write_instance('CONTS')
        self.write_instance('MKOFF ALL')
        # input impedance config to 50 OHm
        self.write_instance('INZ 50')

        print('query instance1a')
        print(self.query_instance('FA?'))
        print(self.query_instance('ST?'))
        print(self.query_instance('TRA?'))
        print(self.query_instance('MKA?'))

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star=sch_star
        self.sch_typ=sch_typ


    def measure(self, parameters):
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        sch_start_time = str(self.sch_star)
        print('indulas' + str(sch_start_time))
        sch_type = str(self.sch_typ)

        print('query instance2')
        print(self.query_instance('FA?'))
        print(self.query_instance('ST?'))
        print(self.query_instance('TRA?'))
        print(self.query_instance('MKA?'))



        if self.instance is None:

            self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                                write_termination='\n', read_termination='\n')

        act = time.time()

        print('act time:' + str(act))

        sch_epoch = float(calendar.timegm(time.strptime(str(sch_start_time), '%Y-%m-%d  %H:%M:%S')))

        print('start date' + str(sch_epoch))
        print('actual date' + str(act))


        sch_sl=0
        sch_i = 0
        while (act > sch_epoch):
            sch_epoch = sch_epoch + (sch_i * 10)
            sch_sl = sch_epoch - act
            sch_i = sch_i + 1

        if sch_type != 'immediate':
            time.sleep(sch_sl)  # wait for the schedule
        start_time = time.time()

        print('hp begin the meas +sleep:'+str(sch_sl))


        for x in range(0, int(interval / period)):
            start_time = time.time()



            #print('marker' + str(self.query_instance("MKA?")))

            #print('also'+str(self.query_instance('FA?')))
            st_num = float(self.instance.query('ST?'))

            sweep_time = float(('%f' % st_num))
            print('st'+str(sweep_time))
            sweep_time=str(sweep_time)

			
			
			
			
            result = self.instance.query('TRA?')



            yield dict(time=start_time, result=result.strip("\r\n\t").split(','), sweep_time=sweep_time)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

