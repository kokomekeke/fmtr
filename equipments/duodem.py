
from equipments import duodem_functions, duodem_phy
import time
from fmeter.measurements.base import fmeter

duodem_functions.hw
'''
my_duodem = duodem_phy.duodem()
print( my_duodem.s)
print(my_duodem.s)
print(my_duodem)
'''
my_duodem = fmeter.get_kernel().service('duodem_phy')
i=1
while i<10:
    print('physical result:'+str(my_duodem.m))
    print('physical pole:' + str(my_duodem.pole))
    time.sleep(1)
'''
from equipments import duodem_phy

my_triangle = duodem_phy.duodem()
print( my_triangle.s)
print(my_triangle.read_byte(1))
print(my_triangle.s)
'''