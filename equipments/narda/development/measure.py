import time
import random
import sys

for x in range(0, 10):
    print(str(time.time()) + ': ' + (', '.join([str(random.randint(0, 100)) for k in range(20001)])))
    time.sleep(1)
