from equipments.equipment_base import Equipment, kernel
import time
import random
from equipments.development import gaussian_distribution
import math

@kernel.service_decorator('urh_band_measure_hp_eq')
class EquipmentURHBandMeasureHP(Equipment):
    obw_data = dict()
    def config(self, parameters):
        print('all hp config parameters' + str(parameters))
        self.check_parameters(["start_f", "stop_f", "gpib_addr_f", "det_f", "rbw_f", "rbw_vbw_f",
                               "ref_level_f", "tracemode_f", "inp_att_f"], parameters)

        self.start_freq = float(parameters['start_f'])
        self.stop_freq = float(parameters['stop_f'])
        self.no_val = int(parameters['no_val_f'])
        self.freq_step = (self.stop_freq - self.start_freq) / (self.no_val)
        self.values = [None] * self.no_val
        self.freqs = [None] * self.no_val
        self.sums = [0] * self.no_val
        self.k_fact=0


        self.obw = float(parameters['obw'])
        time.sleep(1)

    def measure_schedule(self, sch_star, sch_typ):
        print('sch type in dev:' + str(sch_star))
        print('sch type in dev:' + str(sch_typ))
        self.sch_star=sch_star
        self.sch_typ=sch_typ


    def measure(self, parameters, adam_measure):
        gauss=gaussian_distribution.calculate_distribution(41, 0.96)
        print('all hp meas parameters' + str(gauss))
        self.check_parameters(["gpib_addr_f", "interval", "period"], parameters)

        gpib_addr = str(parameters["gpib_addr_f"])
        interval = int(parameters["interval"])
        period = int(parameters["period"])
        no_of_values = 500

        print('PURE dBm lev max:'+str(max(gauss)))
        print('PURE dBm lev min:' + str(min(gauss)))
        self.no_val=len(gauss)
        for x in range(0, int(interval / period)):
            start_time = time.time()

            print('hp measure started'+str(start_time)+':'+str(x))

            #TODO calc obw proper

            self.values=gauss
            self.calculate_obw()


            yield dict(
                time=start_time,
                result=gauss,#(', '.join([str(random.randint(-120, -80)) for k in range(no_of_values)]).strip("\r\n\t").split(',')),
                obw_data=self.obw_data,
                sweep_time=random.randint(0, 100)
            )

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

    def calculate_obw(self):

        obw = [None] * self.no_val
        self.trac = [None] * self.no_val
        act_freq = self.start_freq
        # print('array content:'+str(self.trac))
        # print('curr num of val:'+str(self.no_val))
        # print('curr len of val:'+str(len(self.values)))

        for i, v in enumerate(self.values):
            level = int(v)
            level_dbuv = level + 120
            level_dbm = level + 13
            obw[i] = level_dbm
            self.freqs[i] = act_freq
            self.trac[i] = level_dbuv + self.k_fact
            act_freq = act_freq + self.freq_step

        obw_sum = 0
        for i, v in enumerate(self.values):
            obw_value_mw = 10 ** (obw[i] / 10)  # we ignored the maximum shift, and the result will be the power in mW
            obw_sum += obw_value_mw  # the result is the sum power on the observed band

        border_value_mw = obw_sum * (((100 - self.obw) / 2) / 100)

        left_pow = 0.0
        i_left = 0
        left_freq = 0
        while left_pow < border_value_mw:
            left_value_dbm = obw[i_left]
            left_value_mw = 10 ** (
                    left_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            left_pow += left_value_mw
            left_freq = self.start_freq + (i_left * self.freq_step)
            i_left += 1

        self.obw_data['left_freq'] = left_freq

        # right frequency calculation
        right_pow = 0.0
        right_freq = 0
        i_right = self.no_val - 1
        while right_pow < border_value_mw:
            right_value_dbm = obw[i_right]
            right_value_mw = 10 ** (
                    right_value_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            right_pow += right_value_mw
            right_freq = self.stop_freq - ((self.no_val - 1 - i_right) * self.freq_step)
            i_right -= 1

        self.ch_power_mw = 0  # initial value in mw
        for i_ch_power in range(i_left, i_right, 1):
            curr_power_dbm = float(obw[i_ch_power])
            curr_power_mw = 10 ** (
                        curr_power_dbm / 10)  # we ignored the maximum shift, and the result will be the power in mW
            self.ch_power_mw += curr_power_mw

        # transform ch power to dBm
        self.ch_power_mw = self.ch_power_mw / (float(right_freq) - float(left_freq))
        self.ch_power_dbm = 10 * math.log10(float(self.ch_power_mw))

        self.obw_data['right_freq'] = right_freq
        self.obw_data['band'] = right_freq - left_freq
        self.obw_data['ch_power'] = self.ch_power_dbm
