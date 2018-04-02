from equipments import duodem_functions, duodem_phy
import time
from app.measurements.base import app

duodem_functions.cont_if2_measure(1)
duodem_measure = app.kernel().service('duodem_phy')
i=1
while i<10:
    print('physical result:'+str(duodem_measure.s))
    time.sleep(1)