from app.measurements.base import *
import app
import eventlet
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app.utils import hertz as format_hertz
from app import render_without_request
import pprint
import time
import json
from collections import OrderedDict


@kernel.service_decorator('urh_demodulation')
class MeasureServiceURHDemodulation(MeasureService):
    print("dem measure class")
    SHIFT_NUMBER = 120
    name = 'urh_demodulation'
    FREQ_FFT = 75000
    NO_VAL = 801
    esmb_measure = None
    print('begin the fft config in param')

    equipment_param_keys = [
        'period',
        'interval'
    ]

    related_equipments = {
        'esmb_urh': 'esmb_id',
        'antenna_rotator':'rotator_id',
        'miki_selector':'miki_id'
    }


    export_header_keys_blacklist = [
        'esmb_id'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in esmb_fft" + str(config))
        self.config = config

        print('finished the esmb_fft conf')


