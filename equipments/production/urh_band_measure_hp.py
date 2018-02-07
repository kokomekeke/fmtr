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
        print('sweep_from_lab' + str((parameters['sweep_time'])))

        resolution = float(parameters['rbw_f'])
        vbw_rbw = str(parameters['rbw_vbw_f'])
        reference_level = str(parameters['ref_level_f'])
        det = str(parameters['det_f'])

        self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR', write_termination='\n',
                                                            read_termination='\n')
        self.instance.timeout = 2000000

        print('query instance')

        print('hp urh id' + str(self.query_instance('*IDN?')))

        self.write_instance('CONF:SAN')  # configure as an spectrum analyzer

        start_freq = start_freq / 1000  # start freq in kHz
        if start_freq < 1000:
            self.write_instance(':FREQ:STAR ' + str(start_freq) + ' KHz')
        else:
            self.write_instance(':FREQ:STAR ' + str(start_freq / 1000) + ' MHz')

        stop_freq = stop_freq / 1000  # stop freq in kHz
        if stop_freq < 1000:
            self.write_instance(':FREQ:STOP ' + str(stop_freq) + ' KHz')
        else:
            self.write_instance(':FREQ:STOP ' + str(stop_freq / 1000) + ' MHz')

        if resolution < 1000:
            self.write_instance('BAND:RES ' + str(resolution) + ' Hz')
        else:
            self.write_instance('BAND:RES ' + str(resolution / 1000) + ' KHz')

        vbw = int(resolution) * int(vbw_rbw)

        print('vbw set:' + str(vbw_rbw))

        self.write_instance('BAND:VID ' + str(vbw) + ' Hz')
        print('res bw' + str(self.query_instance('BAND:RES?')))
        print('vid bw' + str(self.query_instance('BAND:VID?')))

        # TODO attenuator set to automatically so we need ommit this parameter

        if inp_att != "-1":
            self.write_instance(':POW:ATT:AUTO ON')
        else:
            self.write_instance(':POW:ATT:AUTO OFF')
            self.write_instance(':POW:ATT ' + str(inp_att))

        time.sleep(0.5)  # kell?

        buff = (self.query_instance(':TRAC:DATA? TRACE1'))  # to get empty buffer in the eth-gpib controller

        print('eredmeny' + str(buff))

        # TODO reference level set automatically so we need ommit this parameter

        self.write_instance(':DISPlay:WINDow:TRACe:Y:RLEVel ' + str(reference_level))

        self.write_instance(':SENS:DET ' + det)

        self.write_instance('MODE ' + str(mode))


        self.write_instance(':INIT:CONT ON')  # TODO we need restart the scanning

        buff = (self.query_instance(':TRAC:DATA? TRACE1'))  # to get empty buffer in the eth-gpib controller

        print('eredmeny' + str(buff))

        self.write_instance('INITiate:REST')

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters):
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        sch_start_time = str(self.sch_star)
        print('indulas' + str(sch_start_time))
        sch_type = str(self.sch_typ)

        if self.instance is None:
            self.instance = self.resource_manager.open_resource('GPIB0::' + gpib_addr + '::INSTR',
                                                                write_termination='\n', read_termination='\n')

        act = time.time()

        print('act time:' + str(act))

        sch_epoch = float(calendar.timegm(time.strptime(str(sch_start_time), '%Y-%m-%d  %H:%M:%S')))

        print('start date' + str(sch_epoch))
        print('actual date' + str(act))

        sch_sl = 0
        sch_i = 0
        while (act > sch_epoch):
            sch_epoch = sch_epoch + (sch_i * 10)
            sch_sl = sch_epoch - act
            sch_i = sch_i + 1

        if sch_type != 'immediate':
            time.sleep(sch_sl)  # wait for the schedule
        start_time = time.time()

        print('hp begin the meas +sleep:' + str(sch_sl))

        for x in range(0, int(interval / period)):
            start_time = time.time()

            st_num = float(self.instance.query(':SWE:TIME?'))

            sweep_time = float(('%f' % st_num))
            print('st' + str(sweep_time))
            sweep_time = str(sweep_time)

            print('res bw' + str(self.query_instance('BAND:RES?')))

            result = self.instance.query(":TRAC:DATA? TRACE1")  # query the trace

            yield dict(time=start_time, result=result.strip("\r\n\t").split(','), sweep_time=sweep_time)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

