print('IMPORT APP.MEASUREMENTS.PRODUCTION.NARDA')

from equipments.equipment_base import *
import time
import calendar
from app.exceptions import MeasureException


@kernel.service_decorator('narda_test_eq')
class EquipmentNarda(Equipment):

    def config(self, parameters):
        self.check_parameters([
            "start_f",
            "stop_f",
            "rbw_f",
            "vbw_f",
            "vbw_mode_f",
            "avg_f",
            "ip_addr_f",
            "port_f",
            "avg_mode_f",
            "avg_f",
            "avg_time_f",
            "ref_level_f"
        ], parameters)

        rbw_f = str(parameters['rbw_f'])
        vbw = str(parameters['vbw_f'])
        vbw_mode = str(parameters['vbw_mode_f'])
        reference_level = str(parameters['ref_level_f'])
        start_freq_float = float(parameters['start_f'])
        stop_freq_float = float(parameters['stop_f'])
        span_float = stop_freq_float - start_freq_float
        center_freq_float_hz = start_freq_float + (span_float / 2)
        center_freq = str(center_freq_float_hz)  # in HZ
        span = str(span_float)  # in HZ
        avg_mode_f = str(parameters['avg_mode_f'])
        avg_f = str(parameters['avg_f'])
        avg_time_f = str(parameters['avg_time_f'])

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])


        self.instance = self.resource_manager.open_resource('TCPIP0::' + ip_addr + '::' + port + '::SOCKET',
                                                            write_termination=';', read_termination=';')

        config = 'SPECTRUM_CONFIG ' + center_freq + ',' + span + ',' + rbw_f + ',' + (
        'ON' if vbw_mode else 'OFF') + ',' + vbw + ',' + reference_level


        print(config)
        print('narda finished')
        print(self.query_instance(config))

        # time.sleep(0.5)  # requered by the instrument

        config = 'SPECTRUM_AVG_CONFIG ' + avg_mode_f + ',' + avg_f + ',' + avg_time_f
        print(self.query_instance(config))

        # self.instance.close()

        swe_stat = 0
        max_query = 1000
        while swe_stat == 0 and max_query > 0:
            stat = self.query_instance('SWEEP_STATE?')
            swe_stat = int(stat.strip('\r\n\t')[0])
            max_query -= 1

        #print('minta spektr'+str(self.query_instance('SPECTRUM? ACT')))

        # time.sleep(0.5)

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star=sch_star
        self.sch_typ=sch_typ

    def measure(self, parameters):
        self.check_parameters(["ip_addr_f", "port_f", "tracemode_f", "det_f", "no_val_f", "interval", "period"],
                              parameters)

        print('narda meres')
        no_of_values = str(parameters['no_val_f'])
        detector = str(parameters['det_f'])
        tracemode = str(parameters['tracemode_f'])
        interval = int(parameters['interval'])
        period = float(parameters['period'])

        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        #sch_start_time = float(parameters['start_time'])

        sch_start_time = str(self.sch_star)
        print('indulas' + str(sch_start_time))
        sch_type = str(self.sch_typ)


        if self.instance is None:
            self.instance = self.resource_manager.open_resource('TCPIP0::' + ip_addr + '::' + port + '::SOCKET',
                                                                write_termination=';', read_termination=';')



        act=time.time()

        print('act time:'+str(act))



        sch_epoch= float(calendar.timegm(time.strptime(str(sch_start_time), '%Y-%m-%d  %H:%M:%S')))

        print('start date'+str(sch_epoch))
        print('actual date'+str(act))

        #calendar.timegm(time.strptime('Jul 9, 2009 @ 20:02:58 UTC', '%b %d, %Y @ %H:%M:%S UTC'))
        #sch_start_time

        act_act= datetime.datetime.fromtimestamp(act)
        print('norm act:'+str(act_act))

        sch_i=0
        sch_sl=0
        while (act > sch_epoch):
            sch_epoch = sch_epoch + (sch_i * 10)
            sch_sl = sch_epoch - act
            sch_i = sch_i + 1

        if sch_type != 'immediate':
            time.sleep(sch_sl)  # wait for the schedule

        print('narda begin the meas +sleep:' + str(sch_sl))

        start_time=time.time()
        for x in range(0, int(interval / period)):

            start_time=start_time+(int(period))


            if detector == 'OFF':
                det = 'SPECTRUM? ' + tracemode
            else:
                det = 'SPECTRUM_DETECTOR? 1,' + tracemode + ',1,' + detector + ',' + no_of_values

            results = self.query_instance(det)
            print('narda_res'+str(results))
            print(det)
            measurement = results.split("\r")
            print(measurement[2])



            if (str(measurement[1]))== str('401'):
                while(1):
                    time.sleep(0.2)
                    if detector == 'OFF':
                        det = 'SPECTRUM? ' + tracemode

                    else:
                        det = 'SPECTRUM_DETECTOR? 1,' + tracemode + ',1,' + detector + ',' + no_of_values


                    results = self.query_instance(det)
                    measurement = results.split("\r")
                    #print(measurement[1])
                    time.sleep(1)



            if len(measurement) < 4:

                raise MeasureException('No result.')


            sweep_req = self.query_instance('SWEEP_STATE?')
            print('sweep_stat'+str(sweep_req))
            sweep=sweep_req.split(',')

            sweep_time = int(sweep[1])

            print('meas_results'+str(measurement[3]))

            yield dict(time=start_time, result=measurement[3].rstrip(',').strip("\r\n\t").split(','), sweep_time=float(sweep_time))



            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

