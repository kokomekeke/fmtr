
import threading
import time
import multiprocessing

e = threading.Event()
e.set()

#ONLY for test purposes!

'''
def runner():
    tname = threading.current_thread().name
    print('Thread waiting for event: %s' % tname)
    e.wait()

    print ('Thread got event: %s' % tname)
    


for t in range(10):
    t = threading.Thread(target=runner)
    threads.append(t)
    t.start()

input('Press enter to set and clear the event:')
e.set()
e.clear()
for t in threads:
    t.join()
print ('All done.')
'''

import threading, collections

class QLock:
    def __init__(self):
        self.lock = threading.Lock()
        self.waiters = collections.deque()
        self.count = 0

    def acquire(self):
        self.lock.acquire()
        if self.count:
            new_lock = threading.Lock()
            new_lock.acquire()
            self.waiters.append(new_lock)
            self.lock.release()
            new_lock.acquire()
            self.lock.acquire()
        self.count += 1
        self.lock.release()

    def release(self):
        with self.lock:
            if not self.count:
                raise ValueError("lock not acquired")
            self.count -= 1
            if self.waiters:
                self.waiters.popleft().release()

    def locked(self):
        return self.count > 0

lock=multiprocessing.RLock() #lock proper

#lock=threading.Lock() #not work proper

def get_first_part(inp):
    print('FIRST part get into fun' + str(e.isSet()))
    #lock.acquire()

    time_begin = time.time()
    e.wait()
    time_aft = time.time()
    print('FIRST part get into fun AFT WAIT;' + str(e.isSet()) + 'SLEEP TIME:' + str(float(time_aft - time_begin)))

    e.clear()
    try:
        data=123
        print('FIRST part before sleep'+str(inp))
        time.sleep(5)
        print('FIRST part after sleep'+str(inp))
    finally:
        e.set()
        #lock.release()
    return data

def get_second_part(inp):
    print('second part get into fun' + str(e.isSet()))
    time_begin=time.time()
    e.wait()
    time_aft=time.time()
    print('second part get into fun AFT WAIT;' + str(e.isSet())+'SLEEP TIME:'+str(float(time_aft-time_begin)))
    e.clear()
    #lock.acquire()


    try:
        data=456
        print('SECOND part before sleep'+str(inp))
        time.sleep(1)
        print('SECOND part after sleep'+str(inp))
    finally:
        e.set()
        #lock.release()
    return data


#call functions
#first=get_first_part()
#second=get_second_part()


'''
p1 = multiprocessing.Process(target = get_first_part, args=(1,))
p2 = multiprocessing.Process(target = get_second_part, args=(2,))
p3 = multiprocessing.Process(target = get_first_part, args=(3,))
p1.start()
#p2.start()
p3.start()
p1.join()
#p2.join()
p3.join()
'''
x = threading.Thread(target=get_first_part, args=(1,))
y = threading.Thread(target=get_second_part, args=(2,))
z = threading.Thread(target=get_first_part, args=(3,))
a = threading.Thread(target=get_first_part, args=(4,))



x.start()
y.start()
z.start()
a.start()
x.join()
y.join()
z.join()
a.join()

#print('FIRST part resp:'+str(first))
#print('SECOND part resp'+str(second))