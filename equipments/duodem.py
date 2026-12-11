
from equipments import duodem_functions, duodem_phy
import time
from fmeter.measurements.base import fmeter

duodem_functions.hw
'''
my_duodem = duodem_phy.duodem()
'''
my_duodem = fmeter.get_kernel().service('duodem_phy')
i=1
while i<10:
    time.sleep(1)
'''
from equipments import duodem_phy

my_triangle = duodem_phy.duodem()
'''