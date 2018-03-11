from equipments.equipment_base import *
import time
import serial


@kernel.service_decorator('duodem_eq')
class EquipmentDuodem(Equipment):

    def crc_calc(self, data, length):
        #only 1 data byte can be choose
        crc_val=0xFFF
        i=0
        while(i<int(length)):
            crc_val=crc_val>>8 #swap bit with 16
            crc_val=crc_val^(data+i)
            crc_val=crc_val^((crc_val&0xFF)>>4)
            crc_val=crc_val^((crc_val<<12)^(crc_val&0xFF))<<5


        return crc_val

    def byte_shifting_transmit(self, data):
        #this function enable to except the 0xFF chars from the string which sign the end of the string
        #input is only 1 Byte the output is 2 Byte
        tag=0xFD
        data=data+3 #byte shifting algorithm
        #return is the concatenated
        result=str(tag)+str(data)
        return result

    def byte_shifting_receive(self, data):
        # this function enable to decode the signed data
        # input is only 2 Byte the output is 1 Byte
        data_decoded = data[2,3]
        data_decoded=data_decoded-3
        return data_decoded

    def command_send(self, data):
        padding_byte=0x00
        begin_byte=0x01
        dsp_code=data[0,1]
        dsp_param=data[2,3]
        command=begin_byte+padding_byte+padding_byte+padding_byte+dsp_code+padding_byte+padding_byte+padding_byte+dsp_param

        return command

    #data streaming parameters: dsp_code=0x01 , dsp_param=0x00 --> data=dsp_param+dsp_param
    #wbfm noise reduce: dsp_code=0x02 , dsp_param=0xFF enable / 0x00 disable
    #cont data request: 0x1E we need repeate it in every 10 seconds
    #triggered meas: 0x1F
    #stop the measure: 0x20
    #continous request from if1: 0x22
    #stop the IF1 measure: 0x23
    #rds measure start: 0x27
    #rds stop: 0x28
    #hw reset: 0xC0
    #temperature request: 0x04



    def config(self, parameters):
        #port=parameters['port']
        interval=parameters['interval']
        period=parameters['period']
        ch1_mod=parameters['ch1_mod_f']
        wbfm_noise_dam=parameters['wbfm_noise_dam_f']
        nbfm_noise_dam=parameters['nbfm_noise_dam_f']
        nbfm_vol=parameters['nbfm_vol_f']
        ch2_meas_mod=parameters['ch2_meas_mod_f']

        print('act config params:'+str(period)+str(ch1_mod)+','+str(wbfm_noise_dam)+','+str(nbfm_noise_dam)+','+str(nbfm_vol)+','+str(ch2_meas_mod))


        ser = serial.Serial('/dev/ttyS0')

        ser.parity = serial.PARITY_NONE
        ser.bytesize = serial.EIGHTBITS
        ser.stopbits = serial.STOPBITS_ONE
        # serial.XOFF
        # new_serial.rts=serial.rts
        # new_serial.dtr=serial.dtr
        ser.baudrate = 9600

        print(ser.name)
        ser.xonxoff = True
        ser.timeout = 2000

        print(ser.get_settings())
        bytes = str.encode('?\r')
        ser.write(bytes)

        #cal the crc_calc function and create the crc value


        s = ser.read(2)  # read 1000 bytes
        print(s)

        ser.close()


    def measure(self, parameters):
        print('doudem during measure')

        self.check_parameters(["ip_addr_f", "port_f", "interval", "period"], parameters)
        '''
        ip_addr = str(parameters['ip_addr_f'])
        port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        if self.instance is None:


        '''
        print('read from duodem')
        ip_addr='10.0.1.4'
        port='1001'
        interval = int(parameters["interval"])
        period = int(parameters["period"])


        self.instance = self.resource_manager.open_resource('TCPIP::' + ip_addr + '::' + port + '::SOCKET',
                                                               write_termination='\r', read_termination='\r')

        for x in range(0, int(interval / period)):
            start_time = time.time()

            gps_coordinates=self.query_instance('CCGPQ,RMC')
            measure_splitted = gps_coordinates.split(',')
            measure_result_n = float((measure_splitted[3]))
            measure_result_e = float((measure_splitted[5]))

            res_n=str((measure_result_n/100))
            res_e=str((measure_result_e/100))


            yield dict(time=start_time, result_n=res_n,  result_e=res_e )


            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

