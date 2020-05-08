from equipments.equipment_base import *
import time
import socket
import visa
from fmeter.common import AddressPeel as peel
from flask import current_app
from fmeter.exceptions import CommunicationError, OpenError

class MockSocket:

    def connect(self, *args):
        pass

    def send(self, *args):
        pass

    def close(self, *args):
        pass

    def recv(self, *args):
        returned_data=('\x10\x14')
        return returned_data.encode()

@kernel.service_decorator('gps_request_eq')
class EquipmentGPSRequest(Equipment):

    def config(self, parameters):
        #self.check_parameters( "ip_addr_f", "port_f")
        try:

            ip_addr = str(parameters['ip_addr_f'])

            # Here we set the 129000 Baud rate

            print('gps ip addr:'+str(ip_addr))
            peel_proc = peel(ip_addr)
            TCP_IP = peel_proc.addr_peel()


            #-----------------------------------------------------------------------
            #itt bele van hegesztve h minden meres elejen teleneten konfiguralja fel
            #a Tibbo eth-serial interfeszt, hogy jo legyen a bitsebessege
            #print("config tibbo")

            BUFFER_SIZE = 1000
            TCP_PORT = 23  # config via telnet

            print('configure TIBBO begin')
            string = 'PBR4/admin'  # fix the required baud rate
            termination_char = '\x0D'
            begin_char = '\x02'
            inband_escape = '\xFF'

            message = bytes(string.encode())

            termination_char = bytes(termination_char.encode())

            begin_char = bytes(begin_char.encode())

            inband_escape = bytes(inband_escape.encode())

            s = self.create_gps_serial_socket()

            s.connect((TCP_IP, TCP_PORT))

            s.send(inband_escape)
            print(inband_escape)
            s.send(begin_char)
            print(begin_char)

            s.send(message)
            print(message)
            s.send(termination_char)
            print(termination_char)

            data = s.recv(BUFFER_SIZE)
            s.close()

            print("received data:", data)
            stringdata = data.decode('utf-8')
            print("tibbo converter finished with:" + str(stringdata))
            print('TIBBO finished')

            time.sleep(15)
            #-----------------------------------------------------------------------

            #print("config gps")

            self.instance = self.resource_manager.open_resource(ip_addr,
                                                                write_termination='\r', read_termination='\r')

            self.instance.timeout=20000
            #print('gps conf succeded')
            #print('gps coordinates' + str(self.instance.query('CCGPQ,RMC')))
        except Exception as ex:
            #current_app.set_instrument_state(slug="field_strength_ek", state=-1)
            self.logger.warning('GPS request, occured error during the communication, in config:'+str(ex))
            raise OpenError

    def create_gps_serial_socket(self):
        if fmeter.get_kernel().app.config['SIMULATE_TIBBO']:
            return MockSocket()
        else:
            return socket.socket(socket.AF_INET, socket.SOCK_STREAM)


    def measure(self, parameters):
        #print('gps during measure')

        '''
        self.check_parameters([
            "ip_addr_f",
            "interval",
            "period"],
            parameters
        )
        '''
        ip_addr = str(parameters['ip_addr_f'])
        #port = str(parameters['port_f'])
        interval = int(parameters["interval"])
        period = int(parameters["period"])

        try:
            self.instance = self.resource_manager.open_resource(ip_addr,
                                                                write_termination='\r', read_termination='\r')

            self.instance.timeout=30000

            for x in range(0, int(interval / period)):
                start_time = time.time()


                gps_coordinates = self.query_instance('CCGPQ,RMC')


                print('curr gps coordinates:'+str(gps_coordinates))
                if str(gps_coordinates)!='-1':
                    measure_splitted = gps_coordinates.split(',')
                    # Lockolt állapot, A=lockolt (IGEN), V=non-locked (NEM)
                    # ez a valasz mondat yaml ben:
                    # "$GPRMC,161403.00,A,4722.84,N,01852.64,E,0.0,0.0,040118,0.0,E*56"
                    locked = measure_splitted[2]
                    measure_result_n = float((measure_splitted[3]))
                    measure_result_e = float((measure_splitted[5]))
                    print('GPS LOCKED stat:'+str(locked))
                    res_n = str((measure_result_n / 100))
                    res_e = str((measure_result_e / 100))

                    if locked=="A":
                        locked_level=1
                    else:
                        locked_level=-1

                    yield dict(
                        time=start_time,
                        locked=locked,
                        locked_level=locked_level,
                        result_n=res_n,
                        result_e=res_e
                    )
                else:
                    #current_app.set_instrument_state(slug="gps_request", state=-1)
                    self.logger.warning('GPS communication error occured')

                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)
        except Exception as ex:
            #current_app.set_instrument_state(slug="gps_request", state=-1)
            self.logger.warning('GPS request, occured error during the communication, no meas data:'+str(ex))
            raise CommunicationError
