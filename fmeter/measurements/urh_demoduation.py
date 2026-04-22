from fmeter.measurements.base import *


class MeasureServiceURHDemodulation(MeasureService):
    name = 'urh_demodulation'
    SHIFT_NUMBER = 120

    FREQ_FFT = 75000
    NO_VAL = 801
    esmb_measure = None

    equipment_param_keys = [
        'period',
        'interval'
    ]

    # related_equipments = {
    #     'esmb_urh': 'esmb_id',
    #     'antenna_rotator':'rotator_id',
    #     'miki_selector':'miki_id'
    # }

    related_equipments = {
        'esmb_urh': 'esmb_id',
        'antenna_rotator': 'rotator_id',
        'agilent_selector': 'agilent_id'
    }

    export_header_keys_blacklist = [
        'esmb_id'
    ]

    def __init__(self, app=None):
        super().__init__(app=app, frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in esmb_fft" + str(config))
        self.config = config

        print('finished the esmb_fft conf')


