import time
import visa
import fmeter
from equipments.equipment_base import *
from fmeter.exceptions import CommunicationError, OpenError

current_kernel = fmeter.get_kernel()
from flask import current_app



@kernel.service_decorator('field_strength_esmb_eq')
class EquipmentFieldStrengthESMB(Equipment):
    current_kernel.app.logger.info('ESMB config running.')

    def config(self, parameters):


        '''
        self.check_parameters([
            "frequency_f",
            "ip_addr_f",
            "port_f",
            "det_f",
            "meas_time_f",
            "bw_f",
            "dem_f",
            "divider_f"
        ], parameters)
        '''

        frequency = float(parameters['frequency_f'])
        ip_addr = str(parameters['ip_addr_f'])
        #port = str(parameters['port_f'])
        meas_time = float(parameters['meas_time_f'])
        bw = float(parameters['bw_f'])
        dem = str(parameters['dem_f'])
        det = str(parameters['det_f'])

        TIME_TO_SLEEP = meas_time/1000

        try:

            self.instance = self.resource_manager.open_resource(ip_addr,
                                                                write_termination='\n', read_termination='\n')

            self.instance.timeout=5

            ref_osc = str(self.instance.query('ROSC:SOUR?'))
            ref_osc = str(ref_osc[0] + ref_osc[1] + ref_osc[2])

            # print('curr ref osc:'+str(ref_osc))
            if ref_osc == 'EXT':
                self.logger.info('ESMB ref osc works properly')

            else:
                self.instance.write('ROSC:SOUR EXT')
                self.logger.warning('ESMB receiver ref clock set to external')
                time.sleep(10)



            self.write_instance('FREQ ' + str(frequency) + ' HZ')
            self.write_instance('BAND ' + str(bw) + ' Hz')
            self.write_instance('INP:ATT:MODE LOWD')
            self.write_instance('INP:ATT:AUTO OFF')
            self.write_instance('MEAS:TIME ' + str(meas_time) + ' ms')
            self.write_instance('DET ' + det)
            self.write_instance('DEM ' + dem)
            self.write_instance('*TRG')

            #itt vissza olvassuk az attenuatort
            att_stat = int(self.query_instance('INPut:ATTenuation:STATe?'))
            if att_stat == 1:
                amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
            else:
                amp_k_fact = 0
            #print('esmb att settings:' + str(amp_k_fact))
            time.sleep(TIME_TO_SLEEP)
        except (OpenError, CommunicationError):
            #current_app.set_instrument_state(slug="field_strength_esmb", state=-1)
            self.logger.warning('ESMB fs, occured error during the communication, config not succeded;')
            raise



    def measure(self, parameters):
        '''
        self.check_parameters([
            "ip_addr_f",
            "port_f",
            "interval",
            "period"
        ], parameters)
        '''

        ip_addr = str(parameters['ip_addr_f'])
        #port = str(parameters['port_f'])

        interval = int(parameters["interval"])
        period = int(parameters["period"])


        if self.instance is None:
            try:
                self.instance = self.resource_manager.open_resource(ip_addr,
                                                                  write_termination='\n', read_termination='\n')
            except (OpenError, CommunicationError):
                current_app.set_instrument_state(slug="field_strength_esmb", state=-1)
                self.logger.warning('ESMB fs, occured error during the communication, meas instance not defined')
                raise

        self.instance.timeout=5

        for x in range(0, int(interval / period)):
            start_time = time.time()

            measurement = self.query_instance('SENS:DATA?')



            # if float(measurement) >= 85:
            #   self.write_instance('INP:ATT:AUTO OFF')
            # else:
            #itt a meresben mar nem allitjuk ay ATT ot...
            #self.write_instance('INP:ATT:AUTO ON')

            try:
                att_stat = int(self.query_instance('INPut:ATTenuation:STATe?'))
                if att_stat == 1:
                    amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
                else:
                    amp_k_fact = 0

                #print('esmb att settings:' + str(amp_k_fact))
                #print('esmb single result:' + str(measurement))

                #print('curr esmb meas data?'+str(measurement))



                yield dict(time=start_time, result=str(measurement), amp_k_fact=amp_k_fact)

                #    current_app.set_instrument_state(slug="field_strength_esmb", state=-1)
                #    self.logger.warning('ESMB fs, occured error during the communication, no data result:')
            except (OpenError, CommunicationError):
                #current_app.set_instrument_state(slug="field_strength_esmb", state=-1)
                self.logger.warning('ESMB fs, occured error during the communication, no data result')
                raise


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)
