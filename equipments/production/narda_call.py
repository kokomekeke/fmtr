import threading
import time
import eth_gpib_exclusive


lock = threading.Lock()

t1 = eth_gpib_exclusive.Fetch(lock, '18')
t2 = eth_gpib_exclusive.Fetch(lock, '8')


def worker(i):
    """thread worker function"""
    val=i%2
    print (val)

    if val==0:

        while(1):
            #print('fft')
            time.sleep(1)
            t2.run('REQDT 2 2 2')


    else:

        while(1):
            #print('hp')
            time.sleep(1)
            t1.run('TRA?')




threads = []
i=1
while i<3:
    t = threading.Thread(target=worker, args=(i,))
    threads.append(t)
    t.start()
    time.sleep(0.5)
    i=i+1