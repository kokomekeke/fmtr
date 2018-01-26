import visa
rm=visa.ResourceManager('@sim')

inst=rm.open_resource('GPIB0::18::INSTR',read_termination='\n', write_termination='\n')
narda=rm.open_resource('TCPIP0::10.0.1.7::55555::SOCKET',read_termination=';', write_termination=';')


print(inst.query('FA?'))
print(inst.query('ST?'))
print(inst.query('TRA?'))
print(inst.query('MKA?'))

res=(narda.query('SPECTRUM_DETECTOR? 1,ACT,1,RMS,2001'))
narda_res=res.split('\r')
print(narda_res[1])
