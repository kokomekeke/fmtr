from equipments.equipment_base import *
import time
import calendar
from fmeter.exceptions import MeasureException
import visa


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

        self.instance = self.resource_manager.open_resource(
            ip_addr,
            write_termination=';',
            read_termination=';'
        )

        # 'SPECTRUM_CONFIG':
        try:
            sc_parameters = f"{center_freq},{span},{rbw_f},{'ON' if vbw_mode else 'OFF'},{vbw},{reference_level}"
            sc_response = self.query_instance(f"SPECTRUM_CONFIG {sc_parameters}")
            self.logger.info(f"Narda 'SPECTRUM_CONFIG' response: {str(sc_response)}")
        except visa.VisaIOError:
            self.logger.error("Narda timeout during 'SPECTRUM_CONFIG' aborting config!")
            return 0

        # 'SPECTRUM_AVG_CONFIG':
        try:
            sac_response = self.query_instance(f"SPECTRUM_AVG_CONFIG {avg_mode_f},{avg_f},{avg_time_f}")
            self.logger.info(f"Narda 'SPECTRUM_AVG_CONFIG' response: {str(sac_response)}")
        except visa.VisaIOError:
            self.logger.error("Narda timeout during 'SPECTRUM_AVG_CONFIG', aborting config!")
            return 0

        # Blocking code until 'SWEEP_STATE' is set.
        swe_stat = 0
        max_query = 1000
        while swe_stat == 0 and max_query > 0:
            stat = self.query_instance('SWEEP_STATE?')
            swe_stat = int(stat.strip('\r\n\t')[0])
            max_query -= 1

    def measure(self, parameters):
        self.check_parameters([
            "ip_addr_f",
            "tracemode_f",
            "det_f",
            "no_val_f",
            "interval",
            "period"
        ], parameters)

        self.logger.info("Narda measurement started")

        # Getting the parameters
        no_of_values = str(parameters['no_val_f'])
        detector = str(parameters['det_f'])
        tracemode = str(parameters['tracemode_f'])
        interval = int(parameters['interval'])
        period = float(parameters['period'])
        reference_level = str(parameters['ref_level_f'])
        ip_addr = str(parameters['ip_addr_f'])

        if self.instance is None:
            self.instance = self.resource_manager.open_resource(
                ip_addr,
                write_termination=';',
                read_termination=';'
            )

        # Build the query command
        if detector == 'OFF':
            query_command = f"SPECTRUM? {tracemode}"
        else:
            query_command = f"SPECTRUM_DETECTOR? 1,{tracemode},1,{detector},{no_of_values}"

        start_time = time.time()

        for x in range(0, int(interval / period)):    
            try:
                results = self.query_instance(query_command)
            except visa.VisaIOError:
                self.logger.warning('Narda timeout during spectrum request, aborting measurement!')
                return 0

            measurement = results.split("\r")

            # TODO: Gyanús hpgy ez a rész totál felesleges és leginkább veszélyes a program müködésére
            # if (str(measurement[1])) == str('401'):
            #     while (1):
            #         time.sleep(0.2)
            #
            #         try:
            #             results = self.query_instance(query_command)
            #         except visa.VisaIOError:
            #             # TODO end from the function
            #             self.logger.warning('narda tmo occured in req')
            #             return 0
            #
            #         time.sleep(1)

            if len(measurement) < 4:
                raise MeasureException(message="No result from Narda")

            result_of_sweep_state_query = self.query_instance("SWEEP_STATE?")

            sweep = result_of_sweep_state_query.split(',')
            sweep_time = int(sweep[1])
            reference = (round(float(reference_level), 0)) + 107
            attenuator = float(10)

            yield {
                'time':        start_time,
                'result':      measurement[3].rstrip(',').strip("\r\n\t").split(','),
                'sweep_time':  float(sweep_time),
                'attenuator':  attenuator,
                'reference':   reference
            }

            end_time = time.time()
            seconds_to_sleep = period - (end_time - start_time)

            if seconds_to_sleep > 0 and int(interval / period) > 1:  # Sleep if needed
                time.sleep(seconds_to_sleep)

            start_time = start_time + (int(period))

        self.logger.info('Narda measurement code finished')
