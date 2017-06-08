import time
import random
import sys

for x in range(0, 30):
    print(str(time.time()) + ': ' + str(random.randint(-1000, 1000) / 100))
    time.sleep(1)
