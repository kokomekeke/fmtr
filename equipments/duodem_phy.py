import serial
import serial.tools.list_ports
import binascii
import time
from equipments.equipment_base import kernel
from equipments.test_triggering import EventSystem



class Fetch():


    def run(self, command):
        print('try to running')

        self.command=command
        while (1):
            #time.sleep(0.6)
            print('command:'+str(self.command))
            if command=='reading':
                print('duodem cont reading')
                duodem.reading(1, 1, 1)
            else:
                print('duodem harvest')
                duodem.read_byte(1)


@kernel.service_decorator('duodem_phy')
class duodem(EventSystem):
    print('trying to init')
    serial_enable=True
    '''
    ser = serial.Serial('/dev/ttyS7')

    ser.parity = serial.PARITY_NONE
    ser.bytesize = serial.EIGHTBITS
    ser.stopbits = serial.STOPBITS_TWO
    # serial.XOFF
    # new_serial.rts=serial.rts
    # new_serial.dtr=serial.dtr
    ser.baudrate = 9600
    # ser.xonxoff=True
    ser.timeout = 200
    '''
    s=10

    def __init__(self):
        #port = '/dev/ttyS7'
        EventSystem.__init__(self)
        self.s = 100
        self.m="none"
        self.pole=True
        #print("init was succeeded+port:"+str(self.ser))



    def framing(self, message):
        input = message

        send = binascii.a2b_hex(input)
        send = bytearray(send)

        addressing = (b'\x00\x00\x00')
        lenght = bytearray.fromhex('{:0002x}'.format(len(send)))
        frame_no = (b'\x00')
        start_byte = (b'\xfe')
        stop_byte = (b'\xff')

        message_to_crc = frame_no + addressing + lenght + send

        # convert all variables to int

        data = message_to_crc

        crc = 65535
        msb = crc >> 8
        lsb = crc & 255
        i = 0
        while i < len(data):
            x = (data[i]) ^ msb
            x ^= (x >> 4)
            msb = (lsb ^ (x >> 3) ^ (x << 4)) & 255
            lsb = (x ^ (x << 5)) & 255
            i = i + 1

        crc = bytearray.fromhex('{:0004x}'.format(((msb << 8) + lsb)))

        send = message_to_crc + crc

        # bit stuffing algorithm
        writeable = b''
        i = 0
        while (1):
            try:
                if send[i] == (255 or 254 or 253):
                    coded_send = send[i] - 253  # coded the chart
                    byte_decoded = bytearray.fromhex('{:0002x}'.format(coded_send))
                    # print(byte_decoded)

                    writeable = writeable + bytearray(b'\xfd') + bytearray(byte_decoded)  #
                else:
                    coded_send = send[i]  # coded the chart
                    byte_decoded = bytearray.fromhex('{:0002x}'.format(coded_send))
                    # print(byte_decoded)

                    writeable = writeable + byte_decoded

            except IndexError:
                break
            i = i + 1

        final_message = start_byte + writeable + stop_byte

        return final_message

    def deframing(self, message):
        mutable_bytes = bytearray(message)

        print('answer before decoding:' + str(mutable_bytes))
        #we need determine the length of the message
        i_m=len(mutable_bytes)

        del mutable_bytes[0]  # remove the 0xFE
        del mutable_bytes[0]  # remove the SQC, here is not any addressing

        i_m = i_m - 4

        crc_get=mutable_bytes[i_m - 1:i_m + 1]
        print('crc come with message:'+str(crc_get))


        del mutable_bytes[i_m - 1:i_m + 2]  # del mutable_bytes[10:11] #remove crc and xff
        # decode message
        try:
            data_phy=mutable_bytes[0]
        except IndexError:
            data_phy =255


        if data_phy == 253:
            print('get into proceessing')
            try:
                data_decode = 0xfd + mutable_bytes[1]
            except IndexError:
                data_decode=0xff
            del mutable_bytes[0] #delete the begin char
            del mutable_bytes[0] #delete the sqc char
            try:
                byte_decoded = bytearray.fromhex('{:0002x}'.format((data_decode)))

            except ValueError:
                byte_decoded=bytearray(b'\xff')


            mutable_bytes = byte_decoded + mutable_bytes
        else:
            mutable_bytes=bytearray(b'\xff')

        #crc check part
        data=bytearray(b'\x00')+mutable_bytes

        #data=b'\x00\xff\x00\x13\x02\x08\x01'

        #crc result \xd2\xe2


        crc = 65535
        msb = crc >> 8
        lsb = crc & 255
        i = 0
        while i < len(data):
            x = (data[i]) ^ msb
            x ^= (x >> 4)
            msb = (lsb ^ (x >> 3) ^ (x << 4)) & 255
            lsb = (x ^ (x << 5)) & 255
            i = i + 1

        crc = bytearray.fromhex('{:0004x}'.format(((msb << 8) + lsb)))
        print("attachable crc:" + str(crc))
        print("comingfrom crc:"+str(crc_get))




        if crc!=crc_get:
            mutable_bytes='wrong data'


        return mutable_bytes

    def reading(self, start_char, end_char, port):
        #this function can be instances

        self.port = port
        self.ser = serial.Serial(self.port)

        self.ser.parity = serial.PARITY_NONE
        self.ser.bytesize = serial.EIGHTBITS
        self.ser.stopbits = serial.STOPBITS_TWO
        # serial.XOFF
        # new_serial.rts=serial.rts
        # new_serial.dtr=serial.dtr
        self.ser.baudrate = 9600
        # self.ser.xonxoff=True
        self.ser.timeout = 200
        self.ser.close()
        self.ser.open()
        message=''
        s=b'\xff'
        print('instance value:'+str(s))
        s = self.ser.read()
        print('first read:'+str())

        #while(end_char!=s[0]):
        i=0
        cnt=0
        while(self.serial_enable==True):
            s = self.ser.read()  # read 1 byte
            message = message+','+str(s[0])
            #time.sleep(0.1)
            if s[0]==37 or i>=57:
                cnt=1
                print('act readed:'+str(s))

            i=i+cnt

        print('actual listened message:'+str(self.serial_enable))

        self.ser.close()

        return message


    def send_message(self, data, port):
        print('data to write:'+str(data))
        self.port = port
        self.ser = serial.Serial(self.port)

        self.ser.parity = serial.PARITY_NONE
        self.ser.bytesize = serial.EIGHTBITS
        self.ser.stopbits = serial.STOPBITS_TWO
        # serial.XOFF
        # new_serial.rts=serial.rts
        # new_serial.dtr=serial.dtr
        self.ser.baudrate = 9600
        # self.ser.xonxoff=True
        self.ser.timeout = 200

        final_message=data
        self.ser.write(final_message)
        #ser.write(b'\xfe\x00\x00\x00\x00\x02\x0b\x04\x03\xd0\xff')
        print('write operand finished')



        return 0

    def read_byte(self, port):
        self.port = port
        self.ser = serial.Serial(self.port)

        self.ser.parity = serial.PARITY_NONE
        self.ser.bytesize = serial.EIGHTBITS
        self.ser.stopbits = serial.STOPBITS_TWO
        # serial.XOFF
        # new_serial.rts=serial.rts
        # new_serial.dtr=serial.dtr
        self.ser.baudrate = 9600
        # self.ser.xonxoff=True
        self.ser.timeout = 200
        #every frame available after then end char self.m variable will be refreshed
        print('try to read+port:'+str(self.ser))
        i = 0
        cnt = 0
        self.pole=True

        self.s = 50
        i2=1
        while(self.serial_enable==True):


            self.s = self.ser.read()
            #wating till a begin char not occur
            while self.s[0]!=254:

                try:
                    self.s=self.ser.read()
                    self.s[0] != 254
                except IndexError:
                    self.ser.close()
                    break


                print('prefix:'+str(self.s))

            trace=self.s
            print('readed')
            #waiting till and end char not occur, meanwhile we store the data to self.m variable

            while self.s[0]!=255:
                self.s = self.ser.read()  # read 1 byte
                message = self.s

                #print('raded byte:'+str(message[0]))


                trace=trace+self.s


                self.pole=bool(1-self.pole)
                i = i + cnt
                #print('part val:'+str(self.s))

            print('include all'+str(self.m))
            #here we need check the crc

            self.m = (trace) #put full message into self.m variable
            #self.pole = bool(1 - self.pole) #the end of the prev process generates a negation of pole
            self.pole=i2
            #print(self.m)
            self.trigger("speakEvent") #assert event after every data packets
            #print('phy read:'+str(self.m))
            i2=i2+1

        print("serial state:"+str(self.serial_enable))
        self.ser.close()



        return (message)

    #query message is required when the message come back immediately, thus we avoid the byte lose
    def query_message(self, data, port):
        self.port = port
        self.ser = serial.Serial(self.port)

        self.ser.parity = serial.PARITY_NONE
        self.ser.bytesize = serial.EIGHTBITS
        self.ser.stopbits = serial.STOPBITS_TWO
        # serial.XOFF
        # new_serial.rts=serial.rts
        # new_serial.dtr=serial.dtr
        self.ser.baudrate = 9600
        # self.ser.xonxoff=True
        self.ser.timeout = 200

        final_message = data
        self.ser.write(final_message)

        s = self.ser.read()  # read 1 byte
        message = s
        message_dec = str(int(s[0]))


        i_m = 1
        while (s != b'\xff'):
            # while (s != b'\xff'):
            i = 1
            # while(s!=b'\xff' and i<8): #henche we separate byte after byte

            s = self.ser.read()  # read 1 bytes
            message = message + s
            message_dec = message_dec + ',' + str(int(s[0]))
            i = i + 1
            i_m = i_m + 1



        # message decoding function
        # request=str(binascii.b2a_hex(message))
        return message

    def close_port(self):
        print('close current port:'+str(self.port))
        serial.Serial(self.port).close()


