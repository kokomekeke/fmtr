import eth_gpib_locked_1
import time
import threading

from flask import current_app

rm=eth_gpib_locked_1.ResourceManager(current_app.config.VISA_BACKEND)

eth_gpib_locked_1.ResourceManager.gpib_virtual_pipe(self=1,ip_address='10.0.2.4',port='1234')
print(rm.list_resources())


fft=rm.open_resource('GPIB::8::INSTR', read_termination='\n',write_termination='\n')
hp=rm.open_resource('GPIB::18::INSTR', read_termination='\n',write_termination='\n')

#print(hp.query('TRA?'))


def worker(i):
    """thread worker function"""
    val=i%2
    print (val)

    if val==0:

        while(1):
            print('hp in')

            print(hp.query('TRA?'))
            time.sleep(0.1)
            #hp.write('TRA')
            #print(hp.read())
            
            


    else:

        while(1):
            print('fft in')
            print(fft.query('REQDT 2 2 2'))
            time.sleep(0.1)
            #fft.write('REQDT 2 2 2')


    


threads = []
i=1
while i<3:
    t = threading.Thread(target=worker, args=(i,))
    threads.append(t)
    t.start()
    time.sleep(0.5)
    i=i+1

