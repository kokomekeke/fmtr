import serial
import serial.tools.list_ports
import binascii
import time

#//A kódolandó üzenet:
#0B 04

#send message incudes both send and receive, the data transfer not good at all in one direction comm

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
    input=data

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

    print("end of the write process")



    s = ser.read()  # read 1 bytes
    message = s
    i_m = 1
    while (s != b'\xff'):
        i = 1
        # while(s!=b'\xff' and i<8): #henche we separate byte after byte

        s = ser.read()  # read 1 bytes
        message = message + s
        i = i + 1
        i_m = i_m + 1

    print(message)

    ser.close()
    # message decoding function
    # request=str(binascii.b2a_hex(message))

    mutable_bytes = bytearray(message)

    print('answer before decoding:' + str(mutable_bytes))

    del mutable_bytes[0]  # remove the 0xFE
    del mutable_bytes[0]  # remove the SQC, here is not any addressing
    # mutable_bytes.remove(0xff)
    i_m = i_m - 4
    print(i_m)
    del mutable_bytes[i_m - 1:i_m + 2]  # del mutable_bytes[10:11] #remove crc and xff
    # decode message

    if mutable_bytes[0] == 253:
        data_decode = 0xfd + mutable_bytes[1]
        del mutable_bytes[0]
        del mutable_bytes[0]
        data_decode = hex(data_decode)
        byte_decoded = bytes(str(data_decode), "ascii")

        mutable_bytes = byte_decoded + mutable_bytes
    else:
        data_decode = mutable_bytes[0]

    print(data_decode)

    #print('answer after  decoding:' + str(mutable_bytes))
    return (mutable_bytes)



#test with request the temperature

ch1_mod_f=1
#temperature=send_message('01000000010000000'+str(ch1_mod_f), 'tttyS1') #ch1 modulation selection, last num is mod type

#start the modulation
send_message('1E', 'tttyS1') #continous IF2 measure



temperature=send_message('0B61','tttyS1') # req

print('temp data for processing:'+str(temperature))


#we need compare the actual crc and calculated crc at the end of the message

#message_to_crc=b'\x00\xff\x00\x13\x02\x08\x01'

message_to_crc=b'\x00\xff\x00\x13\x03\x04\x25\x00'

data=message_to_crc

print("crc decoding:"+str(data))

crc=65535
msb = crc >> 8
lsb = crc & 255
i=0
while i<len(data):

            x = (data[i]) ^ msb
            x ^= (x >> 4)
            msb = (lsb ^ (x >> 3) ^ (x << 4)) & 255
            lsb = (x ^ (x << 5)) & 255
            i=i+1


crc= bytearray.fromhex('{:0004x}'.format(((msb << 8) + lsb)))
print("attachable crc:"+str(crc))

send=message_to_crc+crc

#bit stuffing algorithm


print('crc check finished')


'''
figure out the right seq 
following question which port is currently use
b'\xfe\x00\xfd\x02\x00\x13\x02\x08\x01\xd2\xe2\xff'
\xfe -begin char
\x00 -seq number
\xfd\x02 -FF number
\x00\x13\x02
\x08 -command no value
\x01 -returned value
\xd2\xe2 -crc value
\xff -termination character

'''


'''
ch1_mod_f=1
send_message('01000000010000000'+str(ch1_mod_f), 'tttyS1') #ch1 modulation selection, last num is mod type
wbfm_noise_dam_f='00'
send_message('0100000002000000'+str(wbfm_noise_dam_f), 'tttyS1') #ch1 wbfm_noise_dam_f choose, last two num is 0x00 or 0xFF
nbfm_vol_f='00000000'
send_message('0100000004'+str(nbfm_vol_f), 'tttyS1') #ch1 nbfm_noise_dam_f choose, last eight num (4 byte)is the representation of volume

send_message('0B08','tttyS1') #serial port req

send_message('0A', 'tttyS1') #ACK for high priority instructions

send_message('1E', 'tttyS1') #continous IF2 measure

start_byte='00'
stop_byte='FF'
send_message('1F'+str(start_byte)+str(stop_byte), 'tttyS1') #triggered IF2 measure send_message('1F', 'tttyS1') #continous IF2 measure

send_message('20', 'tttyS1') #IF2 meas stop neccesarry to wait for ack

send_message('22', 'tttyS1') #IF1 meas result request

#send_message('23', 'tttyS1') #IF1 meas stop neccesarry to wait for ack
print("first point")
send_message('24', 'tttyS1') #IF2 meas restart

send_message('27', 'tttyS1') #RDS monitoring start, required to repet the 27 command in every 10 sec

send_message('28', 'tttyS1') #RDS monitoring stop

#refer to  ITU R-SM.128
send_message('0B60', 'tttyS1') #peak löket distribution

send_message('0B61', 'tttyS1') #spectrum

#System level commands###################################################x
#send_message('C0', 'tttyS1') #HW reset


send_message('0B06', 'tttyS1') #device serial num request

send_message('0B08', 'tttyS1') #serial port num request

send_message('0B0F', 'tttyS1') #SW version request
'''
#print("finished")

#read_message('ttyS1')
