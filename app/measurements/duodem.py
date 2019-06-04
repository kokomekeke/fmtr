from app.common import Alert
import datetime
from app.measurements.base import *
from app.models import Equipment as Equipment_db
from app.label_map import TypeLabelMap


@kernel.service_decorator('duodem')
class MeasureServiceDuodem(MeasureService):
    print("duodem measure")
    ADDITIONAL_CALCULATION_PRECISION = 3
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

    export_type = 'DUODEM'

    export_header_labelmap = 'esmb_urh_export'
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'antenna': 4,
        'frequency_f': 5,
        'det_f': 6,
        'interval': 7,
        'period': 8,
        'dem_f': 9,
        'bw_f': 10,
        'divider_f': 11,
        'meas_time_f': 12,
        'level_units': 13,
        'offs_unit': 14,
        'band_unit': 15

    }

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
        Alert(
            name='chart_freq_offs.y',
            min_param='min_limit_freq_offs',
            max_param='max_limit_freq_offs',
            wo_chart=True,
        ),
        Alert(
            name='chart_level.y',
            min_param='min_limit_level',
            max_param='max_limit_level',
            wo_chart=True,
        ),
        Alert(
            name='chart_itu_avg.y',
            min_param='min_limit_itu_avg',
            max_param='max_limit_itu_avg',
            wo_chart=True,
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
                labels_key='data_mpx_fast_category',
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
                labels_key='data_mpx_itu_category',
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
        #sum all of the elements of the currently observed data tuple
        sum_check=0
        used_data=[]
        for check_val in (curr_hist):
            sum_check+=float((check_val['y']))
            if float((check_val['y']))!=0:
                used_data.append(dict(
                        x=str((check_val['x'])),
                        y=str((check_val['y']))))


        #print('curr sum from check:'+str(sum_check))
        return dict(sum_check=sum_check, actual_data=used_data)

    def histo_greater(self, data,old_histo, min_category, max_category, counter):
        # steps
        # 1 calculate the index number
        # 2 fill the new interval with values (last index set to requred number, other set to zero
        # 3 check proper interval selection

        #print('GET into grater than:' + str(data) + 'min cat:' + str(min_category) + 'max cat:' + str(max_category))
        index = 0
        histo=[]

        #get old indices
        old_max_i=len(self.category_values)-1
        new_max_i=int((data-min_category)/self.resolution)

        #boundary_length=(max_category-min_category)/self.resolution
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


    def histo_in_int(self, data, old_histo,min_category, max_category, counter):
        #print('GET into interval:' + str(data))
        #works proper
        index = 0
        max_i=len(self.category_values)-1

        data_i=int((data-min_category)/self.resolution)
        # if (round((float(old_histo[0][index]['x'])), self.rounding) ==round(float(data), self.rounding)):

        histo=[]
        while (index<=max_i):
            try:
                #print('curr data + comparison:'+str(data)+',:'+str(old_histo[0][index]['x']))
                if (data_i==index):
                    current_y = float((float(old_histo[0][index]['y']) + (1 / counter)))
                    current_x = float(float(old_histo[0][index]['x']))
                    histo.append(dict(
                        x=str(current_x),
                        y=str(current_y)))
                    #print('data to append in interval where prev exist:' + str(current_x) + ',:' + str(current_y))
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
        #print('len calc_histo in int' + str(len(histo)))
        return histo

    def histo_smaller(self, data, old_histo, min_category, max_category, counter):
        #steps
        #1 calculate the index shift number
        #2 fill the new interval with values (first index set to requred number, other set to z
        #3 check proper interval selection

        histo=[]
        index = 0

        old_max_i = len(self.category_values)
        new_max_i = ((max_category - data) / self.resolution)+1
        shift_i=new_max_i-old_max_i


        while (index <= int(new_max_i)):
            #print('curr index:'+str(index)+'max_category:'+str(max_category*self.resolution)+'shift num:'+str(shift_i))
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


    def probability_to_percent(self, hist_data, rounder):
        #print('CURR income hist data')
        perc_data=[{'x':float(round(float(d['x']), rounder)), 'y':float(float(d['y'])*100)} for d in hist_data]

        #print('curr perc data:'+str(perc_data))

        return perc_data

    #only need in duodem!!!
    #3x
    def create_histogram(self, data_selector,data, resolution, rounding, weight_counter):
        #rounding to resolution

        histo = []  # reset the old histogram

        #only intiger base rounding allowed
        #base_number=int(data)
        decimals=rounding
        data=(round(float(data), decimals))
        self.resolution=resolution
        self.rounding=rounding

        #print('curr rounded data for histogram:'+str(data))
        #old_histo = self.session.data[data_selector]
        #print('curr min:'+str(old_histo))

        try:
            old_histo = self.session.data[data_selector]
            self.session.data[data_selector] = []
            #print('old histo:'+str(old_histo[0][0]['x']))
            self.category_values=category_values = [float(d['x']) for d in old_histo[0]]
            # carrying out "in the interval","smallert than min","greater than higher"
            #print('CURR old histo for data'+str(data_selector)+':' + str(old_histo))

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
                histo=(self.histo_in_int(data=data, old_histo=old_histo, counter=weight_counter, min_category=min_category, max_category=max_category))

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
        itu_calc_max= (kwargs['itu_calc_max'])
        index_calc_max = (kwargs['index_calc_max'])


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


        #print('HISTO index:'+str(data))
        index_histo=self.create_histogram('chart_index_histo', data, 1, 0, self.cnt)
        index_histo_perc=self.probability_to_percent(index_histo, 0)
        index_values=[float(d['x']) for d in index_histo_perc]


        if act_time >= start_time + 60:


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
        #print('CURR index histogram:'+str(index_histo_perc))
        #only for test    
        check_sum=self.check_histo_valid(index_histo_perc)

        #file_object = open(r'C:\Users\Andras Eszes\duo_histo.txt', 'a+')
        #;DATA'+str(index_histo_perc)+
        #file_object.write('CURR index:'+str(data)+';check sum:'+str(check_sum)+'\n')
        #file_object.write(str(time.time())+str(index_values)+'\n')
        #file_object.close()
        #print('CURR mpx_itu_category:'+str(index_calc_max))

        return dict(
            index_calc_max=index_calc_max,
            itu_calc_max=itu_calc_max,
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
        #print("getting labels for chart in ant rot")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        #print("doing addtiional calculations in ant rot:"+str(kwargs['max_param']))

        level = kwargs['result']
        decoded_rds = kwargs['decoded_rds']
        decoded_ps = kwargs['decoded_ps']
        max_index = round(float(kwargs['max_index']), 3)
        pilot_index = kwargs['pilot_index']
        rds_index = kwargs['rds_index']
        mpx_fast_avg = kwargs['mpx_fast_avg']
        mpx_itu_avg = kwargs['mpx_itu_avg']
        last_max_index =round(float(kwargs['last_max_index']), 3)
        pi_bytes = str(kwargs['pi_bytes'])
        esmb_level = float(kwargs['esmb_level'])
        esmb_freq = float(kwargs['esmb_freq'])
        ps_bytes = str(kwargs['decoded_ps'])
        att_stat = str(kwargs['att_stat'])
        real_frequency = float(kwargs['real_frequency'])
        calc_over = float(kwargs['calc_over'])
        itu_calc_max = kwargs['itu_calc_max']
        index_calc_max = kwargs['index_calc_max']
        print('curr index max:'+str(last_max_index))

        level=float(level)+float(att_stat)
        #print('//PI bytes:'+str(pi_bytes))
        print('//ESMB freq:' + str(esmb_freq))
        print('//ESMB level:' + str(esmb_level))

        calculation = dict(
            lev=level,
            inputval=esmb_level,
            decoded_rds=decoded_rds,
            decoded_ps=decoded_ps,
            esmb_level=esmb_level,
            max_index=last_max_index,
            pilot_index=pilot_index,
            rds_index=rds_index,
            # mpx_fast_avg=mpx_fast_avg,
            ps_bytes=ps_bytes,
            last_max_index=last_max_index,
            # mpx_itu_avg=mpx_itu_avg,
            esmb_freq=esmb_freq,
            real_frequency=real_frequency,
            calc_over=calc_over,
            # index_calc_max=index_calc_max,
            itu_calc_max=itu_calc_max,
            index_calc_max=index_calc_max
        )

        # .physical_value('index_calc_max').set_value_from_owner().set_unit(unit='kHz').append() \
        # .physical_value('mpx_fast_avg').set_value_from_owner().set_unit(unit='dBr').append() \
        # .physical_value('mpx_itu_avg').set_value_from_owner().set_unit(unit='dBr').append() \
        # .physical_value('last_max_index').set_value_from_owner().set_unit(unit='kHz').append() \

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('itu_calc_max').set_value_from_owner().set_unit(unit='dBr').append() \
            .physical_value('max_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('calc_over').set_value_from_owner().set_unit(unit='E-6 Ratio').append() \
            .physical_value('esmb_level').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('pilot_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('rds_index').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('index_calc_max').set_value_from_owner().set_unit(unit='kHz').append() \
            .physical_value('ps_bytes').set_value_from_owner().append()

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
        #print('CHART limit max:' + str(self.session.data))

        return dict(
            **kwargs,
            #min=0,
            #max=100,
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
        #TODO the limit accounts here, let consider only the "y" value
        #print('MIN val:'+str(max(values)))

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

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)
        print('esmb header map:' + str(header_map))
        try:
            header_map['antenna']['value'] = antenna.name
            # Set mapping to detector value
            mapper = TypeLabelMap('det_f')
            detector_value = mapper.get_label(header_map['det_f']['value'], header_map['det_f']['value'])
            header_map['det_f']['value'] = detector_value
            #header_map['interval']['value'] = str(header_map['interval']['value']) + " s"
            header_map['frequency_f']['value'] = str(header_map['frequency_f']['value']) + " Hz"
            header_map['period']['value'] = str(header_map['period']['value']) + " s"
            header_map['meas_time_f']['value'] = str(header_map['meas_time_f']['value']) + " ms"

            header_map['level_units']['value'] = "Időbélyeg, Löket [kHz], MPX avg [dBr], ITU AVG [dBr], RDS löket [kHz], Pilot löket  [kHz], Jelszint [dBuV], Frekvencia eltérés [Hz], Túllépés arány" #TODO all unit in urh "dBuV"

            #header_map['offs_unit']['value'] ="Hz"
            #header_map['band_unit']['value'] ="Hz"

        except BaseException:
            traceback.print_exc()

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['last_max_index'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['mpx_fast_avg'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['mpx_itu_avg'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['rds_index'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['pilot_index'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['esmb_level'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['offs_freq'])]+[self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['calc_over'])]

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
