
from equipments import duodem_functions, duodem_phy
import time
from app.measurements.base import app

duodem_functions.cont_if2_measure(1)
'''
my_duodem = duodem_phy.duodem()
print( my_duodem.s)
print(my_duodem.s)
print(my_duodem)
'''
my_duodem = app.kernel().service('duodem_phy')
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