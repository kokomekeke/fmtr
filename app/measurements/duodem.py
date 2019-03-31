from app.common import Alert
import datetime
from app.measurements.base import *
from app.models import Equipment as Equipment_db


@kernel.service_decorator('duodem')
class MeasureServiceDuodem(MeasureService):
    print("duodem measure")
    SHIFT_NUMBER = 0
    name = 'duodem'
    measure_results = []
    amp_k_fact = 0
    cnt=1
    mpx_cnt=1

    equipment_param_keys = [
        'interval',
        'period',
        'ch1_mod_f',
        'wbfm_noise_dam_f',
        'nbfm_noise_dam_f',
        'nbfm_vol_f',
        'ch2_meas_mod_f',
        'det_f',
        'frequency_f',
        'dem_f',
        'bw_f',
        'divider_f',
        'meas_time_f',
        'ant_addr_first_f',
        'inst_addr_first_f',
        'set_pos_f'

    ]

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
        Alert(
            name='chart_level.y',
            min_param='min_limit_level',
            max_param='max_limit_level'
        ),
        Alert(
            name='chart_freq_offs.y',
            min_param='min_limit_freq_offs',
            max_param='max_limit_freq_offs'
        ),
        Alert(
            name='chart_itu_avg.y',
            min_param='min_limit_itu_avg',
            max_param='max_limit_itu_avg'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in duodem")
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_duodem_f'] = self.equipment_db.port
        self.min_limit = config['min_limit_f']
        self.max_limit = config['max_limit_f']

        # -----------------------ESMB urh-------------------------------------------#
        self.esmb_urh_inst_id = 14  # Additional eq address
        esmb_urh_eq_db = db_session.query(Equipment_db).get(int(self.esmb_urh_inst_id))  #
        self.equipment_params['ip_addr_esmb_f'] = esmb_urh_eq_db.ip_addr
        self.equipment_params['port_esmb_f'] = esmb_urh_eq_db.port
        '''
        # -----------------------Adam relay--------------------------------------#
        self.adam_relay_inst_id = 13  # Additional eq address
        adam_relay_eq_db = db_session.query(Equipment_db).get(int(self.adam_relay_inst_id))  #

        self.equipment_params['ip_addr_adam_f'] = adam_relay_eq_db.ip_addr
        self.equipment_params['port_adam_f'] = adam_relay_eq_db.port
        '''
        # ----------------------Miki selector
        self.miki_selector_inst_id = 12  # Additional eq address
        miki_selector_eq_db = db_session.query(Equipment_db).get(int(self.miki_selector_inst_id))  #

        self.equipment_params['gpib_addr_miki_f'] = miki_selector_eq_db.ip_addr
        # -------------------Antenna rotator
        self.antenna_rotator_inst_id = 11  # Additional eq address
        antenna_rotator_eq_db = db_session.query(Equipment_db).get(int(self.antenna_rotator_inst_id))  #

        self.equipment_params['port_rotator_f'] = db_session.query(Equipment_db).get(self.antenna_rotator_inst_id).peeled_addr

        # -------------------End of Additional instrument params-------------------------------------------#

        super().config_equipment(self.equipment_params)

    @property
    def presentation(self):
        #print('curr index cat for representation:'+str('data_index_category'))
        return [
            dict(
                id='chart1',
                result_name=self.client_result_name,
                data_key='chart_index_histo_perc',
                labels_key='data_index_category',
                title='Index',
                color='rgba(99, 132, 0, 0.8)',
                vertical_title='Löket',
                vertical_unit='%',
                horizontal_title='Löket',
                horizontal_unit='kHz',
            ),
            dict(
                id='chart2',
                result_name=self.client_result_name,
                data_key='chart_fast_avg_histo_perc',
                labels_key='data_mpx_itu_category',
                title='MPX FAST',
                color='rgba(0, 99, 132, 0.4)',
                vertical_title='MPX',
                vertical_unit='%',
                horizontal_title='MPX FAST AVG',
                horizontal_unit='dBr',
            ),
            dict(
                id='chart3',
                result_name=self.client_result_name,
                data_key='chart_itu_avg_histo_perc',
                labels_key='data_mpx_fast_category',
                title='MPX ITU',
                vertical_unit='%',
                color='rgba(200, 0, 132, 0.4)',
                vertical_title='MPX',
                horizontal_title='MPX ITU AVG',
                horizontal_unit='dBr',
            ),
        ]

        super().config_equipment(self.equipment_params)

    def check_histo_valid(self, curr_hist):
        sum_check=0
        used_data=[]
        for check_val in (curr_hist):
            sum_check+=float((check_val['y']))
            if float((check_val['y']))!=0:
                used_data.append(dict(
                        x=str((check_val['x'])),
                        y=str((check_val['y']))))


        print('curr sum from check:'+str(sum_check))
        return dict(sum_check=sum_check, actual_data=used_data)

    def histo_greater(self, data,old_histo, min_category, max_category, counter):
        #TODO it has some problem, CRITICAL
        # steps
        # 1 calculate the index number
        # 2 fill the new interval with values (last index set to requred number, other set to zero
        # 3 check proper interval selection

        print('GET into grater than:' + str(data) + 'min cat:' + str(min_category) + 'max cat:' + str(max_category))
        index = 0
        histo=[]

        #get old indices
        old_max_i=len(self.category_values)-1

        new_max_i=int((data-min_category)/self.resolution)

        #boundary_length=(max_category-min_category)/self.resolution


        #TODO end condition not proper
        while (index <= new_max_i):
            # print('curr index in greater:'+str(index))
            try:
                # print('index :' + str(index) + ',len old:' + str(len(old_histo)))
                if (float(index) <= float(old_max_i)):
                    # in the old histo band
                    #nothing change
                    current_y = float(float(old_histo[0][index]['y']))
                    current_x = float(float(old_histo[0][index]['x']))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))

                elif(index==new_max_i):
                    # print('reached the highest val end')
                    current_y = (1 / counter)
                    current_x = float(data)
                    # last data putting
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))

                else:
                    # fill with dummy zeros
                    # print('index greater fill with dummy:' + str(index))
                    current_y = 0
                    current_x = min_category + ((index * self.resolution))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))


                index += 1
            except IndexError:
                # print('exception occured in greater than')
                break
        return histo

    '''
    def histo_greater_not_work(self, data,old_histo, min_category, max_category, counter):
        #TODO it has some problem, CRITICAL
        # steps
        # 1 calculate the index number
        # 2 fill the new interval with values (last index set to requred number, other set to zero
        # 3 check proper interval selection

        print('GET into grater than:' + str(data) + 'min cat:' + str(min_category) + 'max cat:' + str(max_category))
        index = 0
        histo=[]

        old_len=len(self.category_values)
        shift_value=data-max_category
        shift_index=shift_value/self.resolution
        if min_category<0 and max_category>=0:
            corr_fact=0
        else:
            corr_fact=0

        #end_condition = int(((data + self.resolution) - min_category) / self.resolution)
        end_condition=((max_category-min_category)/self.resolution+shift_index)+corr_fact
        #print('GRATER end cond:' + str(end_condition))

        bound_old_max_index=(max_category-min_category)/self.resolution

        print('CURR greater end condition:' + str(end_condition)+'shift index:'+str(shift_index)+'len array:'+str(len(self.category_values)))

        while (index <= end_condition):
            # print('curr index in greater:'+str(index))
            try:
                # print('index :' + str(index) + ',len old:' + str(len(old_histo)))
                if (float(index) < float(len(self.category_values))):
                    # in the old histo band
                    #nothing change
                    current_y = float(float(old_histo[0][index]['y']))
                    current_x = float(float(old_histo[0][index]['x']))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))
                elif (float(index) == float(end_condition)):
                    # TODO problem occurs with the boundarys
                    # TODO occur a problem from data point
                    #if (index==int(end_condition)):
                    print('index greater regist new data:' + str(index))
                    current_y = (1 / counter)
                    current_x = min_category + ((index * self.resolution))
                    # print('current_x:'+str(current_x))
                    histo.append(dict(
                            x=str(current_x),
                            y=str(current_y)))
                elif(float(bound_old_max_index) <= float(index)):
                        #fill with dummy zeros
                        # print('index greater fill with dummy:' + str(index))
                        current_y = 0
                        current_x = min_category + ((index * self.resolution))
                        histo.append(dict(
                            x=str(current_x),
                            y=str(current_y)))

                else:
                    # print('reached the highest val end')
                    current_y = (1 / counter)
                    current_x = float(data)
                    # last data putting
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))

                # print('GREATER than app data:'+str(current_x)+','+str(current_y)+','+str(max_category))

                index += 1
            except IndexError:
                # print('exception occured in greater than')
                break
        return histo
    '''

    def histo_in_int(self, data, old_histo, counter):
        #print('GET into interval:' + str(data))
        #works proper
        index = 0
        end_cond=len(self.category_values)
        print('Curr old histo in int:'+str(old_histo))
        print('len old_histo'+str(len(self.category_values)))
        histo=[]
        while (index<end_cond):
            try:
                #print('curr data + comparison:'+str(data)+',:'+str(old_histo[0][index]['x']))
                if (round((float(old_histo[0][index]['x'])), self.rounding) ==round(float(data), self.rounding)):
                    current_y = float((float(old_histo[0][index]['y']) + (1 / counter)))
                    current_x = float(float(old_histo[0][index]['x']))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))
                    print('data to append in interval where prev exist:' + str(current_x) + ',:' + str(current_y))
                else:
                    current_y = float(float(old_histo[0][index]['y']))
                    current_x = float(float(old_histo[0][index]['x']))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))

                    # print('data to append in interval 0:'+str(current_x)+',:'+str(current_y))
            except IndexError:
                break
            index += 1
        print('len calc_histo in int' + str(len(histo)))
        return histo

    def histo_smaller(self, data, old_histo, min_category, max_category, counter):
        # TODO it has some problem
        #steps
        #1 calculate the index shift number
        #2 fill the new interval with values (first index set to requred number, other set to z
        #3 check proper interval selection

        #print('GET into smaller than+data:' + str(data) + 'min cat:' + str(min_category) + 'max cat:' + str(max_category))

        #print('CURR smaller shift num:' + str(index_shift_num))
        first_iteration = True
        histo=[]
        index = 0

        old_max_i = len(self.category_values)
        new_max_i = ((max_category - data) / self.resolution)+1
        shift_i=new_max_i-old_max_i


        while (index <= int(new_max_i)):
            print('curr index:'+str(index)+'max_category:'+str(max_category*self.resolution)+'shift num:'+str(shift_i))
            old_histo_index = int(index - shift_i)  # TODO not proper
            try:

                #if index <index_shift_num:
                #fill the new band with zero
                if index== 0:
                        #fill with the required min values
                        current_y = (1 / counter)
                        current_x = data
                elif index<shift_i:
                        #fill the residual band with zeros
                        current_y = 0
                        current_x = (data + (index * self.resolution))

                else:
                    current_y = float(float(old_histo[0][old_histo_index]['y']))
                    current_x = float(float(old_histo[0][old_histo_index]['x']))
                    # print('set x:'+str(current_x)+'set y:'+str(current_y))

                histo.append(dict(
                    x=str(current_x),
                    y=str(current_y)))

            except IndexError:
                break
            index += 1

        return histo

    '''
    def histo_smaller_not_work(self, data, old_histo, min_category, max_category, counter):
        # TODO it has some problem
        #steps
        #1 calculate the index shift number
        #2 fill the new interval with values (first index set to requred number, other set to z
        #3 check proper interval selection

        #print('GET into smaller than+data:' + str(data) + 'min cat:' + str(min_category) + 'max cat:' + str(max_category))

        #print('CURR smaller shift num:' + str(index_shift_num))
        first_iteration = True
        histo=[]
        index = 0

        if min_category < 0 and max_category >= 0:
            index_shift_num = ((min_category - data) / self.resolution)  # TODO check it only required when we are bellow the min
            corr_fact=1
        else:
            index_shift_num = ((min_category - data) / self.resolution)  # TODO check it only required when we are bellow the min
            corr_fact=1

        end_condition = (float(max_category - data)/self.resolution)+corr_fact


        print('CURR smaller end condition:' + str(end_condition)+'shift index:'+str(index_shift_num)+'len array:'+str(len(self.category_values)))
        while (index <= int(end_condition)):
            # print('curr index:'+str(index)+'max_category:'+str(max_category*resolution)+'shift num:'+str(index_shift_num))
            old_histo_index = int(index - index_shift_num)  # TODO not proper
            try:

                if index <index_shift_num:
                    #fill the new band with zero
                    if index== 0:
                        #fill with the required min values
                        current_y = (1 / counter)
                        current_x = data
                    else:
                        current_y = 0
                        current_x = (data + (index * self.resolution))

                        #first_iteration = False

                #elif (int(old_histo_index) >= 0):
                else:
                    #fill with old histo's data

                    # print('curr old histo index:'+str(old_histo_index))
                    current_y = float(float(old_histo[0][old_histo_index]['y']))
                    current_x = float(float(old_histo[0][old_histo_index]['x']))
                    # print('set x:'+str(current_x)+'set y:'+str(current_y))

                #create data for histogram
                histo.append(dict(
                    x=str(current_x),
                    y=str(current_y)))
                # print('set smaller x:' + str(current_x) + 'set y:' + str(current_y)+',shift num:'+str(index_shift_num)+',curr index:'+str(index))

            except IndexError:
                break
            index += 1

        return histo
    '''


    def probability_to_percent(self, hist_data, rounder):
        #print('CURR income hist data')
        perc_data=[{'x':float(round(float(d['x']), rounder)), 'y':float(float(d['y'])*100)} for d in hist_data]

        #print('curr perc data:'+str(perc_data))

        return perc_data

    #only need in duodem!!!
    #TODO 3x
    def create_histogram(self, data_selector,data, resolution, rounding, weight_counter):
        #TODO problem occured, rounding to resolution
        # TODO histogram part index
        histo = []  # reset the old histogram

        #only intiger base rounding allowed
        #base_number=int(data)
        decimals=rounding
        data=(round(float(data), decimals))
        self.resolution=resolution
        self.rounding=rounding



        #TODO round incoming data accoring to the resolution


        #print('curr rounded data for histogram:'+str(data))
        #old_histo = self.session.data[data_selector]
        #print('curr min:'+str(old_histo))

        try:
            old_histo = self.session.data[data_selector]
            self.session.data[data_selector] = []
            #print('old histo:'+str(old_histo[0][0]['x']))
            self.category_values=category_values = [float(d['x']) for d in old_histo[0]]
            #TODO carrying out "in the interval","smallert than min","greater than higher"
            #print('CURR old histo for data'+str(data_selector)+':' + str(old_histo))
            # TODO result normalization, before calculation!!!
            normalized=[[]]
            weight=((weight_counter-1)/weight_counter)
            for d in old_histo[0]:
                normalized[0].append(dict(
                    x=str(d['x']),
                    y=str(float(d['y'])*weight)))


            old_histo=normalized
            #print('normalized results:'+str(normalized)+'counter:'+str(self.cnt))

            #print('curr category values:'+str(category_values))
            min_category = min(category_values)
            max_category = max(category_values)
            if float(data) > float(max_category):
                histo = self.histo_greater(data=data, old_histo=old_histo, min_category=min_category,  max_category=max_category, counter=weight_counter)

            elif float(data) < float(min_category):
                histo=self.histo_smaller(data=data, old_histo=old_histo, min_category=min_category, max_category=max_category, counter=weight_counter)
            else: #we are in the band
                histo=(self.histo_in_int(data=data, old_histo=old_histo, counter=weight_counter))

        except KeyError:
            #in the first round when there is no data
            #print('begin exception occured')
            histo.append(dict(
                x=str((data)),
                y=str(1)))
        #print('current histogram for duodem:'+str(data_selector)+str(histo))

        return histo

    def optimize_data_for_chart(self, **kwargs):
        #print("optimizing data for chart in ant rot")
        data = str(kwargs['last_max_index'])  # .strip("\r\n\t")
        data_fast_avg = str(kwargs['mpx_fast_avg'])
        data_itu_avg = str(kwargs['mpx_itu_avg'])
        start_time = float(kwargs['start_for_chart'])
        act_time = float(kwargs['act_for_chart'])
        data_limit_min = self.min_limit
        data_limit_max = self.max_limit

        esmb_lev = float(kwargs['esmb_level'])
        offs_freq = float(kwargs['offs_freq'])

        #print('current chart limit:' + str(data_limit_min) + 'max,:' + str(data_limit_max))
        #print('calculated offs:' + str(offs_freq))

        x_resolution = 1
        # x axis max representation
        index_max = 10
        mpx_itu_avg_max = 10
        mpx_fast_avg_max = 10

        chart = dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
            y=self.do_calculation(data, 0, 0)
        )
        chart_limit_max = dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data_limit_max
        )

        chart_limit_min = dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data_limit_min
        )

        chart_level = dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
            y=self.do_calculation(esmb_lev, 0, 0)
        )

        chart_freq_offs = dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
            y=self.do_calculation(offs_freq, 0, 0)
        )

        if act_time >= start_time + 60:
            chart_itu_avg = dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_itu_avg, 0, 0)
            )
            chart_fast_avg = dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_fast_avg, 0, 0)
            )
        else:

            chart_itu_avg = dict(
            )
            chart_fast_avg = dict(
            )


        print('HISTO index:'+str(data))
        index_histo=self.create_histogram('chart_index_histo', data, 0.1, 1, self.cnt)
        index_histo_perc=self.probability_to_percent(index_histo, 1)
        index_values=[float(d['x']) for d in index_histo_perc]

        a=1
        #if a==1:
        if act_time >= start_time + 60:
            #itu_avg_histo=dict()
            #itu_avg_histo_perc=dict()

            #print('MPX counter:'+str(mpx_cnt))

            fast_avg_histo = self.create_histogram('chart_fast_avg_histo', float(data_fast_avg), 0.1, 1, self.mpx_cnt)
            fast_avg_histo_perc = self.probability_to_percent(fast_avg_histo, 1)
            itu_avg_histo = self.create_histogram('chart_itu_avg_histo', data_itu_avg, 0.1, 1, self.mpx_cnt)

            itu_avg_histo_perc = self.probability_to_percent(itu_avg_histo, 1)

            self.mpx_cnt+=1

        else:
            #until 60 sec fill with zeros

            fast_avg_histo = [{'x': 0.0, 'y':0.0}]
            fast_avg_histo_perc = [{'x': 0.0, 'y': 0.0}]
            #mpx_values = dict()

            itu_avg_histo = [{'x': 0.0, 'y': 0.0}]
            itu_avg_histo_perc = [{'x': 0.0, 'y': 0.0}]

        #
        mpx_itu_values = [float(d['x']) for d in itu_avg_histo_perc]
        mpx_fast_values = [float(d['x']) for d in fast_avg_histo_perc]
        print('CURR index histogram:'+str(index_histo_perc))

        #only for test    
        check_sum=self.check_histo_valid(index_histo_perc)

        file_object = open(r'C:\Users\Andras Eszes\duo_histo.txt', 'a+')
        #;DATA'+str(index_histo_perc)+
        file_object.write('CURR index:'+str(data)+';check sum:'+str(check_sum)+'\n')
        file_object.write(str(time.time())+str(index_values)+'\n')
        file_object.close()

        print('CURR index data:'+str(index_histo_perc))
        print('CURR index category:' + str(index_values))


        #print('curr chart_fast_avg:'+str(chart_fast_avg))
        #print('calculated mpx fast avg:' + str(fast_avg_histo_perc))
        #print('calculated mpx itu avg:' + str(itu_avg_histo_perc))
        #TODO division not proper!!!, correct it (neg number also not occured

        return dict(
            chart=chart,
            chart_fast_avg=chart_fast_avg,
            chart_itu_avg=chart_itu_avg,
            chart_limit_max=chart_limit_max,
            chart_limit_min=chart_limit_min,
            chart_index_histo=index_histo,
            chart_fast_avg_histo=fast_avg_histo,
            chart_itu_avg_histo=itu_avg_histo,
            chart_index_histo_perc=index_histo_perc,
            chart_fast_avg_histo_perc=fast_avg_histo_perc,
            chart_itu_avg_histo_perc=itu_avg_histo_perc,
            index_category=index_values,
            mpx_itu_category=mpx_itu_values,
            mpx_fast_category=mpx_fast_values,
            chart_level=chart_level,
            chart_freq_offs=chart_freq_offs
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in ant rot")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        print("doing addtiional calculations in ant rot")

        level = kwargs['result']
        decoded_rds = kwargs['decoded_rds']
        decoded_ps = kwargs['decoded_ps']
        max_index = kwargs['max_index']
        pilot_index = kwargs['pilot_index']
        rds_index = kwargs['rds_index']
        mpx_fast_avg = kwargs['mpx_fast_avg']
        mpx_itu_avg = kwargs['mpx_itu_avg']
        last_max_index = kwargs['last_max_index']
        pi_bytes = str(kwargs['pi_bytes'])
        esmb_lev = float(kwargs['esmb_level'])
        esmb_freq = float(kwargs['esmb_freq'])
        ps_bytes = str(kwargs['decoded_ps'])
        att_stat = str(kwargs['att_stat'])
        real_frequency = float(kwargs['real_frequency'])
        calc_over = float(kwargs['calc_over'])

        level=float(level)+float(att_stat)
        #print('//PI bytes:'+str(pi_bytes))
        #print('//ESMB freq:' + str(esmb_freq))

        calculation = dict(
            lev=level,
            inputval=esmb_lev,
            decoded_rds=decoded_rds,
            decoded_ps=decoded_ps,
            max_index=max_index,
            pilot_index=pilot_index,
            rds_index=rds_index,
            mpx_fast_avg=mpx_fast_avg,
            ps_bytes=ps_bytes,
            last_max_index=last_max_index,
            mpx_itu_avg=mpx_itu_avg,
            esmb_freq=esmb_freq,
            real_frequency=real_frequency,
            calc_over=calc_over

        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('max_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('pilot_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('rds_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('mpx_fast_avg').set_value_from_owner().set_unit(unit='dBr').append() \
            .physical_value('last_max_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('mpx_itu_avg').set_value_from_owner().set_unit(unit='dBr').append() \
            .physical_value('inputval').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('esmb_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('ps_bytes').set_value_from_owner().append() \
            .physical_value('real_frequency').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('calc_over').set_value_from_owner().set_unit(unit='E-6 Ratio').append()
        self.logger.warning('Output %s' % calculation_representation_builder)

        # print('represented build:'+str(calculation_representation_builder.build()))
        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        calculation = dict()

        calculation_representation_builder = self.create_additional_calculation_builder(calculation)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        #super().map_chart_data(**kwargs)

        #print('final displaying histo:' + str(kwargs['chart_index_histo']))
        print('final category histo:' + str(kwargs['index_category']))

        return dict(
            **kwargs,
            data=self.session.data['chart'],
            data_limit_max=self.session.data['chart_limit_max'],
            data_limit_min=self.session.data['chart_limit_min'],
            data_itu_avg=self.session.data['chart_itu_avg'],
            data_fast_avg=self.session.data['chart_fast_avg'],
            data_index_histo=kwargs['chart_index_histo'],
            data_fast_avg_histo=kwargs['chart_fast_avg_histo'],
            data_itu_avg_histo=kwargs['chart_itu_avg_histo'],
            data_index_category=kwargs['index_category'],
            data_mpx_fast_category=kwargs['mpx_fast_category'],
            data_mpx_itu_category=kwargs['mpx_itu_category'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in self.session.data['chart']]
        return dict(
            **kwargs,
            min=min(values),
            max=max(values),
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=0,
            value=data['result'])]

    # ------------------
    #
    # def optimize_data_for_last_max_index(self, row):
    #     print("optimizing data for chart in duodem")
    #     data = row['last_max_index']
    #     # data=row
    #
    #     print('duodem data' + str(data))
    #
    #     return dict(
    #         x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
    #         y=data
    #     )
    #
    # def optimize_data_for_avg_index(self, row):
    #     print("optimizing data for chart in duodem")
    #     data = row['mpx_itu_avg']
    #     # data=row
    #
    #     print('duodem data' + str(data))
    #
    #     return dict(
    #         x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
    #         y=data
    #     )
    #
    # def get_labels_for_chart(self):
    #     print("getting labels for chart in duodem")
    #     # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
    #     return []
    #
    # def optimize_data_for_fast_avg(self, row):
    #     print("optimizing data for chart in duodem")
    #     data = row['mpx_fast_avg']
    #     # data=row
    #
    #     print('duodem data' + str(data))
    #
    #     return dict(
    #         x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
    #         y=data
    #     )
    #
    # def get_labels_for_chart(self):
    #     print("getting labels for chart in duodem")
    #     # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
    #     return []
    #
    #
    # """ Egyszerű és nem túl elegáns megoldás erre: b'\xb2\x03' ==> 'b203' """
    # def decode_pi_bytes(self, input):
    #     # TODO: ??better solution??
    #     return str(input).replace("\\x","")[2:-1]
    #
    #
    # def get_additional_calculation(self, measure_fast_avg, measure_avg_index, rds_index, inputval, decoded_rds, decoded_ps, max_index, pilot_index, last_max_index, pi_bytes):
    #     print("doing addtiional calculations in duodem:" + str(measure_fast_avg) + ',' + str(measure_avg_index))
    #
    #
    #     measure_avg_index = float(measure_avg_index)
    #     measure_fast_avg = float(measure_fast_avg)
    #
    #     pi_bytes = self.decode_pi_bytes(pi_bytes)
    #
    #     calculation = {
    #
    #         'fast_avg': measure_fast_avg,
    #         'avg_index': measure_avg_index,
    #         'rds_index': rds_index,
    #         'max_index': max_index,
    #         'inputval': inputval,
    #         'pilot_index': pilot_index,
    #         'last_max_index': last_max_index,
    #         'decoded_ps': str(decoded_ps.decode("utf-8")),
    #         'pi_bytes': pi_bytes,
    #
    #     }
    #
    #     calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
    #         .physical_value('meas_name_1').set_value('Duodem mérési adatok:').append() \
    #         .physical_value('inputval').set_value_from_owner().set_unit(unit='dBuV').append() \
    #         .physical_value('last_max_index').set_value_from_owner().set_unit(unit='kHz').append() \
    #         .physical_value('max_index').set_value_from_owner().set_unit(unit='kHz').append() \
    #         .physical_value('fast_avg').set_value_from_owner().set_unit(unit='dBr').append() \
    #         .physical_value('avg_index').set_value_from_owner().set_unit(unit='dBr').append() \
    #         .physical_value('pilot_index').set_value_from_owner().set_unit(unit='kHz').append() \
    #         .physical_value('rds_index').set_value_from_owner().set_unit(unit='kHz').append() \
    #         .physical_value('meas_name_2').set_value('Duodem dekodolt RDS:').append() \
    #         .physical_value('pi_bytes').set_value(calculation['pi_bytes']).set_unit(unit='char').append() \
    #         .physical_value('decoded_ps').set_value(calculation['decoded_ps']).set_unit(unit='char').append() \
    #
    #     app.kernel().app.logger.warning('Additional calculation %s' % calculation_representation_builder)
    #
    #     return calculation_representation_builder.build()
    #
    # def run(self):
    #     print("duodem running measure")
    #     # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
    #
    #     #self.rotator_measure = app.kernel().service('antenna_rotator')
    #
    #     #rot_status = self.rotator_measure.rot_status
    #
    #     #while rot_status == False:
    #     #    print('act rot status:' + str(rot_status))
    #     #    rot_status = self.rotator_measure.rot_status
    #     #    time.sleep(1)
    #
    #     socket = app.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         labels=self.get_labels_for_chart(),
    #         config=render_without_request('measurements/' + self.name + '/config_form_static.html',
    #                                       shift_number=self.SHIFT_NUMBER,
    #                                       measure_config=self.get_label_value_map())
    #     ))
    #
    #     self.measure_fast_avg = []
    #     self.measure_avg_index = []
    #     self.measure_last_max_index = []
    #
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params):
    #             print('results from duodem:'+str(row))
    #             self.measure_fast_avg.append(self.optimize_data_for_fast_avg(row))
    #             self.measure_avg_index.append(self.optimize_data_for_avg_index(row))
    #             self.measure_last_max_index.append(self.optimize_data_for_last_max_index(row))
    #             print('duod fast_avg' + str(self.measure_fast_avg))
    #             print('duod avg_index' + str(self.measure_avg_index))
    #             calculation = self.get_additional_calculation(row['mpx_fast_avg'], row['mpx_itu_avg'], row['rds_index'], row['inputval'], row['decoded_rds'], row['decoded_ps'], row['max_index'], row['pilot_index'], row['last_max_index'], row['pi_bytes'])
    #             readable_calculation = LabelMap.get_label_value_map('additional_calculations', calculation)
    #
    #
    #             chart_data = dict(
    #                 data_last_max=self.measure_last_max_index,
    #                 data=self.measure_fast_avg,
    #                 data_h=self.measure_avg_index,
    #                 time_point=row['time'],
    #                 additional_calculation=readable_calculation,
    #
    #             )
    #             print('duodem chart data' + str(chart_data))
    #             self.save_result(row, chart_data)
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))
    #
    # def generate_export_item(self, measure_result: MeasureResult, k_factor):
    #     data = measure_result.data
    #
    #     return [datetime.datetime.fromtimestamp(data['time']).strftime('%H:%M:%S')] + [data['result_n'],
    #                                                                                    data['result_e']]
