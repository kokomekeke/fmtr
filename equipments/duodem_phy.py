import serial
import serial.tools.list_ports
import binascii

#//A kódolandó üzenet:
#0B 04

def send_message(data, port):
    ser = serial.Serial('/dev/ttyS1')

    ser.parity = serial.PARITY_NONE
    ser.bytesize = serial.EIGHTBITS
    ser.stopbits = serial.STOPBITS_TWO
    # serial.XOFF
    # new_serial.rts=serial.rts
    # new_serial.dtr=serial.dtr
    ser.baudrate = 9600

    print(ser.name)
    # ser.xonxoff=True
    ser.timeout = 200

    #input=data
    input='0B04'

    send=binascii.a2b_hex(input)
    send=bytearray(send)


    addressing=(b'\x00\x00\x00')
    lenght= bytearray.fromhex('{:0002x}'.format(len(send)))
    print(lenght)
    frame_no=(b'\x00')
    crc_bytes=(b'\x03\xd0')
    start_byte=(b'\xfe')
    stop_byte=(b'\xff')

    message_to_crc=frame_no+addressing+lenght+send
    print("to crc:"+str(message_to_crc))


    #convert all variables to int
    print('forward to crc:'+str(message_to_crc))

    data=message_to_crc

    crc=65535
    msb = crc >> 8
    lsb = crc & 255
    i=0
    while i<len(data):
            print(data[i])
            x = (data[i]) ^ msb
            x ^= (x >> 4)
            msb = (lsb ^ (x >> 3) ^ (x << 4)) & 255
            lsb = (x ^ (x << 5)) & 255
            i=i+1


    crc= bytearray.fromhex('{:0004x}'.format(((msb << 8) + lsb)))
    print("attachable crc:"+str(crc))


    send=message_to_crc+crc

    #bit stuffing algorithm
    writeable=b''
    i=0
    print(send[0])
    while(1):
        try:
            if send[i]==(255 or 254 or 253):
                coded_send=send[i]-253 #coded the chart
                byte_decoded=bytearray.fromhex('{:0002x}'.format(coded_send))
                #print(byte_decoded)

                writeable=writeable+bytearray(b'\xfd')+bytearray(byte_decoded) #
            else:
                coded_send = send[i]  # coded the chart
                byte_decoded = bytearray.fromhex('{:0002x}'.format(coded_send))
                #print(byte_decoded)

                writeable=writeable+byte_decoded

        except IndexError:
            break
        i=i+1

    print(writeable)

    final_message=start_byte+writeable+stop_byte
    #send the final message
    ser.write(final_message)
    #ser.write(b'\xfe\x00\x00\x00\x00\x02\x0b\x04\x03\xd0\xff')


    s = ser.read() #read 1 bytes
    message=s
    i_m=1
    while(s!=b'\xff'):
        i=1
        #while(s!=b'\xff' and i<8): #henche we separate byte after byte

        s = ser.read() #read 1 bytes
        message=message+s
        i=i+1
        i_m=i_m+1

    print(message)

    ser.close()
    #message decoding function
    #request=str(binascii.b2a_hex(message))

    mutable_bytes = bytearray(message)

    print('answer before decoding:'+str(mutable_bytes))

    del mutable_bytes[0] #remove the 0xFE
    del mutable_bytes[0] #remove the SQC, here is not any addressing
    #mutable_bytes.remove(0xff)
    i_m=i_m-4
    print(i_m)
    del mutable_bytes[i_m-1:i_m+2] #del mutable_bytes[10:11] #remove crc and xff
    #decode message

    if mutable_bytes[0]==253:
        data_decode=0xfd+mutable_bytes[1]
        del mutable_bytes[0]
        del mutable_bytes[0]
        data_decode=hex(data_decode)
        byte_decoded = bytes(str(data_decode), "ascii")

        mutable_bytes=byte_decoded+mutable_bytes
    else:
        data_decode=mutable_bytes[0]


    print(data_decode)



    print('answer after  decoding:'+str(mutable_bytes))
    ser.close()

send_message('ee','tttyS1')
#read_message('ttyS1')
