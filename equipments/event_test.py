
import threading
import time
import multiprocessing

e = threading.Event()
threads = []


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
lock = threading.Lock()

def get_first_part(inp):
    lock.acquire()
    try:
        data=123
        print('FIRST part before sleep')
        time.sleep(5)
        print('FIRST part after sleep')
    finally:
        lock.release()
    return data

def get_second_part(inp):
    lock.acquire()
    try:
        data=456
        print('SECOND part before sleep')
        time.sleep(1)
        print('SECOND part after sleep')
    finally:
        lock.release()
    return data


#call functions
#first=get_first_part()
#second=get_second_part()

p1 = multiprocessing.Process(target = get_first_part, args=(1))
p2 = multiprocessing.Process(target = get_second_part)
p3 = multiprocessing.Process(target = get_first_part, args=(3))
p1.start()
#p2.start()
p1.join()
#p2.join()
p3.start()
p3.join()

#print('FIRST part resp:'+str(first))
#print('SECOND part resp'+str(second))