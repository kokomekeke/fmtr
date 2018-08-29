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


        #-----------------------ESMB urh-------------------------------------------#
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

        self.equipment_params['port_rotator_f'] = antenna_rotator_eq_db.port
        # -------------------End of Additional instrument params-------------------------------------------#



        super().config_equipment(self.equipment_params)

    #only need in duodem!!!
    #TODO 3x
    def create_histogram(self, data_selector, data, lowest_data, highest_data, x_resolution):
        # TODO histogram part index
        histo = []  # reset the old histogram
        #TODO resolution should be obtained from

        print('current data for histogram:'+str(data_selector)+',lowest'+str(lowest_data)+',highest:'+str(highest_data), x_resolution)
        index_max = int(round(highest_data,0)+1)
        #index_start = int(round(lowest_data,0))
        index_start=0
        try:
            #reset session data
            old_histo = self.session.data[data_selector]
            self.session.data[data_selector] = []
        except KeyError:
            old_histo = []
        print('RAW current old histo:'+str(data_selector)+str(old_histo))
        i_hist=index_start
        while(i_hist<index_max):
        #for i_hist in range(index_start, index_max, x_resolution):
            if (float(data) >= float(i_hist) and float(i_hist + x_resolution) > float(data)):
                try:
                    current_y = float(float(old_histo[0][i_hist]['y']) + 1)
                    print('exception not occured y in set set to:' + str(current_y))
                    print('curr value:'+str(data)+','+str(i_hist))
                except:
                    current_y = float(1)
                    print('exception occured y in set set to:' + str(current_y))
                    print('curr value:' + str(data)+','+str(i_hist))
                histo.append(dict(
                    x=str(i_hist),
                    y=str(current_y)))
            elif (float(i_hist) < lowest_data):
                histo.append(dict(x=i_hist))
            else:

                try:
                    current_y = float(old_histo[0][i_hist]['y'])
                    print('exception not occured y set to:'+str(current_y))
                    print('curr value:' + str(data)+','+str(i_hist))

                except:
                    current_y = float(0)
                histo.append(dict(
                    x=str(i_hist),
                    y=str(current_y)))
            i_hist=i_hist+x_resolution
        print('RESULT current histo:'+str(data_selector)+str(histo))


        return histo


    def optimize_data_for_chart(self, **kwargs):
        print("optimizing data for chart in ant rot")
        data = str(kwargs['last_max_index']) #.strip("\r\n\t")
        data_fast_avg = str(kwargs['mpx_fast_avg'])
        data_itu_avg = str(kwargs['mpx_itu_avg'])
        start_time=float(kwargs['start_for_chart'])
        act_time=float(kwargs['act_for_chart'])
        data_limit_min = self.min_limit
        data_limit_max = self.max_limit
        x_resolution = 1
        # x axis max representation
        index_max = 10
        mpx_itu_avg_max = 10
        mpx_fast_avg_max = 10

        chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data, 0, 0)
        )
        chart_limit_max = dict(
        x = datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
        y = data_limit_max)

        chart_limit_min = dict(
        x = datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
        y = data_limit_min)

        chart_fast_avg=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_fast_avg, 0, 0)
        )
        if act_time>=start_time+60:
            chart_itu_avg=dict(
                    x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    y=self.do_calculation(data_itu_avg, 0, 0)
            )
        else:
            chart_itu_avg = dict(
            )

        if (self.session.data['chart'])==[]:
            self.index_maximum=chart['y']
            self.index_minimum=chart['y']
        if self.index_maximum<=chart['y']:
            self.index_maximum=chart['y']
        if self.index_minimum>=chart['y']:
            self.index_minimum=chart['y']
        index_histo=self.create_histogram('store_index_histo', data, self.index_minimum, self.index_maximum, 1)
        #index_values=[float(d['x']) for d in index_histo]
        index_values = []
        index_histo_to_chart = []
        master_counter=0
        for d in index_histo:
            try:
                curr_values = [float(d['y'])]
                index_values = index_values + [float(d['x'])]
                index_histo_to_chart = index_histo_to_chart + [d]
                master_counter = master_counter + 1
            except KeyError:
                index_values = index_values  # nothing happen



        if (self.session.data['chart'])==[]:
            self.fast_avg_maximum=chart_fast_avg['y']
            self.fast_avg_minimum=chart_fast_avg['y']
        if self.fast_avg_maximum<=chart_fast_avg['y']:
            self.fast_avg_maximum=chart_fast_avg['y']
        if self.fast_avg_minimum>=chart_fast_avg['y']:
            self.fast_avg_minimum=chart_fast_avg['y']

        fast_avg_resolution=((self.fast_avg_maximum+1)-self.fast_avg_minimum)/master_counter
        print('counter res' + str(fast_avg_resolution))

        fast_avg_histo=self.create_histogram('store_fast_avg_histo', data_fast_avg, self.fast_avg_minimum, self.fast_avg_maximum, 1)
        #mpx_values = [float(d['x']) for d in fast_avg_histo]
        # TODO implement resolution of mpx adaptively as the same length, excite max index of for loop
        mpx_values = []
        fast_avg_histo_to_chart = []
        for d in fast_avg_histo:
            try:
                curr_values = [float(d['y'])]
                mpx_values = mpx_values + [float(d['x'])]
                fast_avg_histo_to_chart = fast_avg_histo_to_chart + [d]
            except KeyError:
                mpx_values = mpx_values
        #TODO itu_avg_resolution=((self.fast_avg_maximum+1)-self.fast_avg_minimum)/master_counter
        itu_avg_histo=self.create_histogram('store_itu_avg_histo', data_fast_avg, self.fast_avg_minimum, self.fast_avg_maximum, 1)
        itu_avg_histo_to_chart = []
        for d in itu_avg_histo:
            try:
                curr_values = [float(d['y'])]
                itu_avg_histo_to_chart = itu_avg_histo_to_chart + [d]
            except KeyError:
                curr_values=1


        return dict(chart=chart, chart_fast_avg=chart_fast_avg, chart_itu_avg=chart_itu_avg, chart_limit_max=chart_limit_max, chart_limit_min=chart_limit_min , chart_index_histo=index_histo_to_chart, chart_fast_avg_histo=fast_avg_histo_to_chart, chart_itu_avg_histo=itu_avg_histo_to_chart,store_index_histo=index_histo, store_fast_avg_histo=fast_avg_histo, store_itu_avg_histo=itu_avg_histo, index_category=index_values, mpx_category=mpx_values)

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
        mpx_itu_avg= kwargs['mpx_itu_avg']
        last_max_index = kwargs['last_max_index']
        pi_bytes = kwargs['pi_bytes']

        calculation = dict(
            lev=level,
            decoded_rds=decoded_rds,
            decoded_ps=decoded_ps,
            max_index=max_index,
            pilot_index=pilot_index,
            rds_index=rds_index,
            mpx_fast_avg=mpx_fast_avg,
            pi_bytes=pi_bytes,
            last_max_index=last_max_index,
            mpx_itu_avg=mpx_itu_avg

        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('lev').set_value_from_owner().set_unit(unit='dBuV/m').append() \
            .physical_value('max_index').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('pilot_index').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('rds_index').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('mpx_fast_avg').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('last_max_index').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('mpx_itu_avg').set_value_from_owner().set_unit(unit='Hz').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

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
        super().map_chart_data(**kwargs)

        print('final displaying histo:' + str(kwargs['chart_index_histo']))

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
            data_mpx_category=kwargs['mpx_category'],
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
