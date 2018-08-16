import threading
import time
from equipments import duodem_threading, duodem_functions, duodem_phy


lock = threading.Lock()

t1 = duodem_threading.Fetch('18')
t2 = duodem_threading.Fetch('8')

#this routine create the continuosly reading on serial port
def worker(i, port):
    """thread worker function"""
    val=i%2
    print (val)

    if val==0:


        #print('fft')

        t2.run(0, port)


    else:

        #while(1):
            res=t1.run(1, port)

            print(res)
            time.sleep(10)


def process_start(ports):
    threads = []
    i=0
    while i<2:
        t = threading.Thread(target=worker, args=(i,ports,))
        threads.append(t)
        t.start()
        time.sleep(4)
        i=i+1


