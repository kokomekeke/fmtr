from equipments.equipment_base import *
import time
from equipments.production import esmb_urh, antenna_rotator, miki_selector, agilent_selector
import visa
import datetime
from fmeter.exceptions import CommunicationError, OpenError
from statistics import median


@kernel.service_decorator('esmb_urh_eq')
class EquipmentEsmbURH(Equipment):
    measurement=0
    offset_freq=0
    bandw=0
    att_stat=0
    real_frequency=0
    agilent_module = None
    rotator_module = None
    agilent_req = False



    def config(self, parameters):
        #THIS FUN ONLY SET THE ESMB RECEIVER
        #print('act emsb conf params'+str(parameters))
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
        self.agilent_module = None
        self.rotator_module = None
        self.agilent_req = parameters.get('agilent_req_f', False)

        self.frequency=frequency = float(parameters['frequency_f'])
        ip_addr = str(parameters['ip_addr_esmb_f'])
        port = str(parameters['port_esmb_f'])
        meas_time = float(parameters['meas_time_f'])
        bw = float(parameters['bw_f'])
        dem = str(parameters['dem_f'])
        det = str(parameters['det_f'])
        divider_f = str(parameters['divider_f'])
        self.rot_req = (parameters['rot_req_f'])


        try:


            #valid wait till rotator is active
            self.instance = self.resource_manager.open_resource(ip_addr,
                                                                write_termination='\n', read_termination='\n')


            self.instance.timeout = 10

            # self.miki_module = miki_selector.EquipmentMikiSELECTOR()
            # self.miki_module.config(parameters)
            # print("pamareters", parameters)

            if self.agilent_req:
                self.agilent_module = agilent_selector.EquipmentAgilentSELECTOR()
                self.agilent_module.config(parameters)

            if self.rot_req == True:
                self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.setting_calibrated(parameters)


            print('begin esmb-urh measurement addressing' + str(ip_addr))
            self.write_instance('FREQ ' + str(frequency) + ' HZ')
            self.write_instance('BAND ' + str(bw) + ' Hz')
            self.write_instance('INP:ATT:MODE '+str(divider_f))
            self.write_instance('MEAS:TIME ' + str(meas_time) + ' ms')
            self.write_instance('DET ' + det)
            self.write_instance('DEM ' + dem)
            self.write_instance('*TRG')
            self.write_instance('INP:ATT:AUTO ON')



            #print('esmb id:'+str(self.query_instance('*IDN?')))

            print('act esmb config addressing end')
        #except Exception as ex:

        except (OpenError, CommunicationError): #old version


            fmeter.get_kernel().app.logger.warning("Exception occured in esmb_urh configuration;")

            raise



    def duod_meas(self, parameters):
        ip_addr = str(parameters['ip_addr_esmb_f'])
        port = str(parameters['port_esmb_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        self.rot_req = (parameters['rot_req_f'])

        values_for_median=[]

        try:

            if self.instance is None:
                self.instance = self.resource_manager.open_resource(ip_addr,
                                                                    write_termination='\n', read_termination='\n')

                # choose the required measure mode


            self.write_instance("SENS:FUNC 'FREQuency:OFFSet'")
            self.write_instance("SENS:FUNC 'BAND'")

            '''
            self.miki_module = miki_selector.EquipmentMikiSELECTOR()
            self.miki_module.config(parameters)
            

            if self.rot_req == True:
                self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.setting_calibrated(parameters)
            '''

            #print('Curr inteval for esmb:'+str(interval)+'period:'+str(period))
            start = time.time()
            while datetime.datetime.now().timestamp() - start < int(parameters['interval']):
            #for x in range(0, int(interval / period)):
                start_time = time.time()

                try:
                    measurement_all = self.query_instance('SENS:DATA?')
                except visa.VisaIOError:
                    # TODO end from the function
                    #print('TMO exception occured')
                    return 0

                splitted_measurement_data = measurement_all.split(',')

                #print("ESMB-DUODEM data result:" + str(measurement_all))


                self.measurement = splitted_measurement_data[0]

                values_for_median.append(float(self.measurement))
                self.median = median(values_for_median)
                self.offset_freq = float(splitted_measurement_data[1])
                self.bandw = float(splitted_measurement_data[2])

                # if float(measurement) >= 85:
                #   self.write_instance('INP:ATT:AUTO OFF')
                # else:
                # else:
                self.write_instance('INP:ATT:AUTO ON')

                att = int(self.query_instance('INPut:ATTenuation:STATe?'))
                if att == 1:
                    # TODO: akkor itt most ez is egy globális változóba íródjon?
                    self.att_stat = 30  # this variable is a global variable, we need to store it for the later reuse
                else:
                    self.att_stat = 0


                self.measurement = float(splitted_measurement_data[0])+float(self.att_stat)
                self.offset_freq = float(splitted_measurement_data[1])
                self.bandw = float(splitted_measurement_data[2])
                self.real_frequency=float(float(parameters['frequency_f']))+ float(self.offset_freq)
                #self.att_stat = int(self.query_instance('INPut:ATTenuation:STATe?'))


        #except Exception as ex:

        except (OpenError, CommunicationError): #old version

            # release miki and rotator

            fmeter.get_kernel().app.logger.warning("Exception occured in duodem esmb_urh;")

            raise

        finally:
            # self.agilent_module = agilent_selector.EquipmentAgilentSELECTOR()
            self.agilent_module.release_agilent()
            # self.miki_module = miki_selector.EquipmentMikiSELECTOR()
            # self.miki_module.release_miki()

            if self.rot_req == True:
                # self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.release_rotator()

    def measure(self, parameters):
        '''
        self.check_parameters([
            "ip_addr_f",
            "port_f",
            "interval",
            "period"
        ], parameters)
        '''

        ip_addr = str(parameters['ip_addr_esmb_f'])
        port =  str(parameters['port_esmb_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        print('TRY to begin MEASURE in ESMB-URH')

        try:

            if self.instance is None:
                self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                                    write_termination='\n', read_termination='\n')

                # choose the required measure mode

            self.instance.timeout=10

            '''
            self.miki_module = miki_selector.EquipmentMikiSELECTOR()
            self.miki_module.config(parameters)

            if self.rot_req == True:
                self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
                self.rotator_module.setting_calibrated(parameters)

            '''
            time.sleep(float(parameters['meas_time_f']) / 1000)  # WAIT ONE DETECTOR PERIOD
            time.sleep(0.5)

            self.write_instance("SENS:FUNC 'FREQuency:OFFSet'")
            self.write_instance("SENS:FUNC 'BAND'")
            print('esmb id:'+str(self.instance.query('*IDN?')))

            print('meas conf end esmb_urh')
            for x in range(0, int(interval / period)):
                start_time = time.time()

                try:
                    measurement_all = self.query_instance('SENS:DATA?')
                except visa.VisaIOError:
                    # TODO end from the function
                    print('TMO exception occured')
                    return 0

                splitted_measurement_data = measurement_all.split(',')

                print("data result:" + str(measurement_all))

                self.measurement = splitted_measurement_data[0]
                self.offset_freq = float(splitted_measurement_data[1])
                self.bandw = float(splitted_measurement_data[2])

                # if float(measurement) >= 85:
                #   self.write_instance('INP:ATT:AUTO OFF')
                # else:
                # else:
                self.write_instance('INP:ATT:AUTO ON')


                att_stat = int(self.query_instance('INPut:ATTenuation:STATe?'))
                if att_stat == 1:
                    # TODO: akkor itt most ez is egy globális változóba íródjon?
                    amp_k_fact = 30  # this variable is a global variable, we need to store it for the later reuse
                else:
                    amp_k_fact = 0

                yield dict(
                    time=start_time,
                    result=self.measurement,
                    amp_k_fact=amp_k_fact,
                    offset_freq=self.offset_freq,
                    bandw=self.bandw)


                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)

        #except Exception as ex:
        except (OpenError, CommunicationError): #old version
            #release miki and rotator
            fmeter.get_kernel().app.logger.warning("Exception occured in esmb_urh;")

        finally:
            if self.agilent_module is not None:
                self.agilent_module.release_agilent()
            if self.rot_req == True and self.rotator_module is not None:
                self.rotator_module.release_rotator()

        # finally:
        #
        #     # self.agilent_module = agilent_selector.EquipmentAgilentSELECTOR()
        #     self.agilent_module.release_agilent()
        #     # self.miki_module = miki_selector.EquipmentMikiSELECTOR()
        #     # self.miki_module.release_miki()
        #
        #     if self.rot_req == True:
        #         # self.rotator_module = antenna_rotator.EquipmentAntennaROTATOR()
        #         self.rotator_module.release_rotator()

