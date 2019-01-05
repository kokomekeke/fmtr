print('IMPORT APP.MEASUREMENTS.PRODUCTION.NARDA')

from equipments.equipment_base import *
import time
import calendar
from app.exceptions import MeasureException
import visa
from flask import current_app
from app.exceptions import CommunicationError


@kernel.service_decorator('narda_eq')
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



        try:
            self.instance = self.resource_manager.open_resource(ip_addr,
                                                                write_termination=';', read_termination=';')

            self.instance.timeout=5



            spect_setup = 'SPECTRUM_CONFIG ' + center_freq + ',' + span + ',' + rbw_f + ',' + (
                'ON' if vbw_mode else 'OFF') + ',' + vbw + ',' + reference_level


            sp_resp=self.instance.query(spect_setup)

            self.logger.info('narda setup spect:'+str(sp_resp))


            config = 'SPECTRUM_AVG_CONFIG ' + avg_mode_f + ',' + avg_f + ',' + avg_time_f
            conf_resp=self.instance.query(config)
            self.logger.info('narda config:'+str(conf_resp))
            #print('nra swe  pre conf:' + str(self.instance.query('SWEEP_STATE?')))

            time.sleep(1)
            swe_stat = 0
            max_query = 1000
            while swe_stat == 0 and max_query > 0:
                stat = str(self.instance.query('SWEEP_STATE?'))
                #print('sweep stat:'+str(stat))

                try:
                    swe_stat = int(stat.strip('\r\n\t')[0])
                except Exception as ex:
                    self.logger.warning('narda config swe time request error:' + str(ex))

                    break
                max_query -= 1
        except CommunicationError:
                #current_app.set_instrument_state(slug="narda", state=-1)
                self.logger.warning('NARDA, occured error during the communication, in config')
                raise




    def measure(self, parameters):
        self.check_parameters([
            "ip_addr_f",
            "tracemode_f",
            "det_f",
            "no_val_f",
            "interval",
            "period"
        ], parameters)

        self.logger.info('narda meas begin in prod')

        no_of_values = str(parameters['no_val_f'])
        detector = str(parameters['det_f'])
        tracemode = str(parameters['tracemode_f'])
        interval = int(parameters['interval'])
        period = float(parameters['period'])
        reference_level = str(parameters['ref_level_f'])

        ip_addr = str(parameters['ip_addr_f'])

        try:
            if self.instance is None:
                self.instance = self.resource_manager.open_resource(ip_addr,
                                                                    write_termination=';', read_termination=';')
        except CommunicationError:
            current_app.set_instrument_state(slug="narda", state=-1)
            self.logger.warning('narda, occured error during the communication, in meas config')
            raise

        self.instance.timeout=5

        start_time = time.time()
        for x in range(0, int(interval / period)):


                start_time = start_time + (int(period))


                try:
                    if detector == 'OFF':
                        det = 'SPECTRUM? ' + tracemode
                    else:
                        det = 'SPECTRUM_DETECTOR? 1,' + tracemode + ',1,' + detector + ',' + no_of_values


                    results = str(self.instance.query(det))

                    #results=''.join(results)
                    #print('narda_res' + str(results))
                    # print(det)


                    measurement = results.split("\r")


                    if (str(measurement[1])) == str('401'):
                        while (1):
                            time.sleep(0.2)
                            if detector == 'OFF':
                                det = 'SPECTRUM? ' + tracemode

                            else:
                                det = 'SPECTRUM_DETECTOR? 1,' + tracemode + ',1,' + detector + ',' + no_of_values

                            try:
                                results = self.instance.query(det)
                            except visa.VisaIOError:
                                # TODO end from the function
                                self.logger.warning('narda tmo occured in req')
                                return 0

                            measurement = results.split("\r")
                            # print(measurement[1])
                            time.sleep(1)
                except CommunicationError:
                    #current_app.set_instrument_state(slug="narda", state=-1)
                    self.logger.warning('narda, occured error during the communication, in meas config')
                    measurement=0
                    raise

                if len(measurement) < 4:
                    raise MeasureException(message='No result.')

                try:
                    sweep_req = self.instance.query('SWEEP_STATE?')
                    #print('sweep_stat' + str(sweep_req))

                    sweep = sweep_req.split(',')

                    sweep_time = int(sweep[1])

                    reference=(round(float(reference_level), 0))+107

                    attenuator=float(10)

                    #print('meas_results' + str(measurement[2]))

                    yield dict(
                        time=start_time,
                        result=measurement[2].rstrip(',').strip("\r\n\t").split(','),
                        sweep_time=float(sweep_time),
                        attenuator = attenuator,
                        reference = reference
                    )
                    # print(measurement[2])
                except CommunicationError:
                    #current_app.set_instrument_state(slug="narda", state=-1)
                    self.logger.warning('narda, occured error during the communication, in meas config')
                    raise


                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)
