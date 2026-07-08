from math import ceil

from sqlalchemy import desc

import fmeter
from fmeter.common import ArrayAlert
from fmeter.measurements.base import *
from fmeter.models import Antenna, Measure
from fmeter.models import Equipment as Equipment_db


class MeasureURHBandMeasureServiceHP(MeasureService):
    name = 'urh_band_measure_hp'

    # modified by Kornel
    ADDITIONAL_CALCULATION_PRECISION = 6

    equipment_param_keys = [
        'start_f',
        'stop_f',
        'rbw_f',
        'det_f',
        'no_val_f',
        'interval',
        'period',
        'tracemode_f',
        'rbw_vbw_f',
        'ref_level_f',
        'inp_att_f',
        'sweep_time',
        'agilent_req_f'
    ]

    equipment_sch = [
        'start_time_sch',
        'sch_type'
    ]

    alerts = [
        ArrayAlert(
            name='data',
            suffix='y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    # adam_measure = None
    # agilent_selector = None

    export_type = 'OBW'
    export_header_labelmap = 'narda_export'
    export_header_keys_blacklist = [
        'period',
        'interval',
        'ref_level_f',
        'vbw_f',
        'vbw_mode_f'
    ]
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'start_f': 4,
        'stop_f': 5,
    }

    def __init__(self, app=None):
        super().__init__(app=app, frontend_enabled=False)
        self.agilent_selector = None

    def resolve_minor_configurations(self, run: MeasureRun):
        """
        A seged meres konfiguraciojanak feloldasa
        :param run:
        :return:
        """
        print('CURR daam conf:'+str(run.measure.configuration))
        # if 'adam_id' in run.measure.configuration:
        #     run.measure.esmb_measure = db_session.query(Measure).get(run.measure.configuration['adam_id'])

        # TODO: ez mi? kellez ide??
        if 'agilent_id' in run.measure.configuration:
            run.measure.esmb_measure = db_session.query(Measure).get(run.measure.configuration['agilent_id'])

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.config['step'] = round((int(self.config['stop_f']) - int(self.config['start_f'])) / int(self.config['no_val_f']), 2)
        self.min_limit = config['min_limit_f']
        self.max_limit = config['max_limit_f']

        '''
        #-----------------------ESMB urh-------------------------------------------#
        self.esmb_urh_inst_id = 14  # Additional eq address
        esmb_urh_eq_db = db_session.query(Equipment_db).get(int(self.esmb_urh_inst_id))  #

        self.equipment_params['ip_addr_esmb_f'] = esmb_urh_eq_db.ip_addr
        self.equipment_params['port_esmb_f'] = esmb_urh_eq_db.port
        '''
        #-----------------------Adam relay--------------------------------------#
        # self.adam_relay_inst_id = 13  # Additional eq address
        # adam_relay_eq_db = db_session.query(Equipment_db).get(int(self.adam_relay_inst_id))  #
        #
        # self.equipment_params['ip_addr_adam_f'] = adam_relay_eq_db.ip_addr
        # self.equipment_params['port_adam_f'] = adam_relay_eq_db.port

        #----------------------Miki selector
        # self.miki_selector_inst_id = 12  # Additional eq address
        # miki_selector_eq_db = db_session.query(Equipment_db).get(int(self.miki_selector_inst_id))  #
        #
        # self.equipment_params['gpib_addr_miki_f'] = miki_selector_eq_db.ip_addr

        # ----------------------Agilent selector
        self.agilent_selector_inst_id = 20  # Additional eq address
        agilent_selector_eq_db = db_session.query(Equipment_db).get(int(self.agilent_selector_inst_id))  #

        self.equipment_params['serial_addr_f'] = agilent_selector_eq_db.ip_addr

        #-------------------Antenna rotator
        self.antenna_rotator_inst_id = 11  # Additional eq address
        antenna_rotator_eq_db = db_session.query(Equipment_db).get(int(self.antenna_rotator_inst_id))  #

        self.equipment_params['port_rotator_f'] = antenna_rotator_eq_db.port
        #-------------------End of Additional instrument params-------------------------------------------#


        self.equipment_params['start_time_sch'] = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
        self.equipment_params['sch_type'] = str(self.get_sch_type())  # TODO 2nd case parameter not accepted

        if int(self.config['no_val_f']) < self.data_target_len * 2:
            self.config['data_chunks_len'] = 1
        else:
            self.config['data_chunks_len'] = ceil(int(self.config['no_val_f']) / self.data_target_len)
        print('tyhu gec000')
        super().config_equipment(self.equipment_params)
        if self.equipment_params.get('agilent_req_f'):
            self.agilent_selector = self.get_agilent_selector()
        print('ez igen nagy baj')

    def run(self):
        # return self.get_equipment().measure(self.equipment_params, self.adam_measure)
        # return self.get_equipment().measure(self.equipment_params, self.agilent_selector)
        self.agilent_selector = self.get_agilent_selector()

        return self.get_equipment().measure(
            self.equipment_params,
            self.agilent_selector
        )

    # def give_schedule(self, sch):
    #     print("configing sch in urh hp")
    #     self.sch = sch
    #     self.equipment_sch['start_time_sch'] = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
    #     self.equipment_sch['sch_type'] = str(self.get_sch_type())  # TODO 2nd case parameter not accepted
    #
    #     print('asserted:' + str(self.equipment_sch['start_time_sch']))
    #     print('asserted type:' + str(self.equipment_sch['sch_type']))
    #
    #     print('hp eq sch:' + str(self.equipment_sch))
    #
    #     super().give_schedule(self.equipment_sch)

    def optimize_data_for_chart(self, **kwargs):
        #print("optimizng data for charts in urh hp")

        lo_freq=float(self.config['lo_freq_f'])
        # row = row.strip("\r\n\t")
        # data = row.split(',')
        data = kwargs['result']
        left_freq = round(kwargs['obw_data']['left_freq'], 6)
        right_freq = round(kwargs['obw_data']['right_freq'], 6)
        obw_val = round(kwargs['obw_data']['band'], 6)

        self.config['no_val_f'] = data_len = int(len(data))
        self.calculate_chunk_len(data_len)

        start = float(self.config['start_f'])
        step = float(self.config['step'])
        #
        # current_adam_ant_addr = self.adam_measure.measure_results
        # print('current left freq:'+str(left_freq))
        #
        # print('current antenna:' + str(current_adam_ant_addr))
        current_agilent_ant_addr = self.agilent_selector.measure_results
        print('current left freq:'+str(left_freq))

        print('current antenna:' + str(current_agilent_ant_addr))

        chart_data = []
        obw_data = []

        # TODO shift the frequency scale
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                chart_data.append(dict(
                    x=(start + (step * index))+lo_freq,
                    y=self.do_calculation(v, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
                ))
                if float(start+lo_freq + (step * index * self.config['data_chunks_len']))>=left_freq and float(start+lo_freq + (step * index * self.config['data_chunks_len']))<=right_freq:
                    obw_data.append(dict(
                        x=(start+lo_freq + (step * index * self.config['data_chunks_len'])),
                        y=self.max_limit
                    ))
                else:
                    obw_data.append(dict(
                        x=(start+lo_freq + (step * index * self.config['data_chunks_len'])),
                        y=self.min_limit
                    ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                chart_data.append(dict(
                    x=(start+lo_freq + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]), self.equipment_params['k_factor'],
                                          self.SHIFT_NUMBER)
                ))
                if float(start+lo_freq + (step * index * self.config['data_chunks_len']))>=left_freq and float(start+lo_freq + (step * index * self.config['data_chunks_len']))<=right_freq:
                    obw_data.append(dict(
                        x=(start+lo_freq + (step * index * self.config['data_chunks_len'])),
                        y=self.max_limit
                    ))
                else:
                    obw_data.append(dict(
                        x=(start+lo_freq + (step * index * self.config['data_chunks_len'])),
                        y=self.min_limit
                    ))
                index += 1
        return dict(chart=chart_data, chart_obw=obw_data)

    def get_additional_calculation(self, **kwargs):

        calculation = dict(
            sweep_time=kwargs['sweep_time'],
            left_freq=round(kwargs['obw_data']['left_freq'], 6),
            right_freq=round(kwargs['obw_data']['right_freq'], 6),
            calc_cf=round(kwargs['obw_data']['calc_cf'], 6),
            obw_val=round(kwargs['obw_data']['band'], 6),
            ch_power=round(kwargs['obw_data']['ch_power'], 6),
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation)\
            .physical_value('sweep_time').set_value_from_owner().set_unit(unit='s').append() \
            .physical_value('left_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('right_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('calc_cf').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('obw_val').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('ch_power').set_value_from_owner().set_unit(unit='dBm').append()

        return calculation_representation_builder.build()

    @property
    def presentation(self):
        return [
            dict(
                id='chart',
                slug=self.name,
                result_name=self.client_result_name,
                handler_name=self.client_handler_name,
                data_key='chart',
                labels_key='labels',
                horizontal_title='Frekvencia',
                vertical_title='Jelszint',
                horizontal_unit='Hz',
                vertical_unit='dBuV',
            )
        ]

    def get_indicators(self, **kwargs):

        calculation = dict(
            # attenuator=kwargs['attenuator'],
            # reference=float(kwargs['reference'])+self.equipment_params['k_factor'],
            # sweep_time=kwargs['sweep_time'],
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) #\
        #     .physical_value('attenuator').set_value_from_owner().append() \
        #     .physical_value('reference').set_value_from_owner().append() \
        #     .physical_value('sweep_time').set_value_from_owner().set_unit(unit='ms').append()

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        # self.agilent_selector = fmeter.get_kernel().service('agilent_selector')
        self.result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
        self.edges = dict(max=self.result_max, min=(self.result_max - 140))

        return dict(
            result_max=self.result_max,
            edges=self.edges,
            **base_kwargs
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)
        return dict(
            **kwargs,
            right_freq=round(kwargs['obw_data']['right_freq'], 6),
            left_freq=round(kwargs['obw_data']['left_freq'], 6),
            ch_power=round(kwargs['obw_data']['ch_power'], 6),
            calc_cf=round(kwargs['obw_data']['calc_cf'], 6),
            data=kwargs['chart'],
            obw_curve=kwargs['chart_obw'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in kwargs['chart']]
        return dict(
            **kwargs,
            min=min(values),
            max=max(values),
        )

    # def run(self):
    #     print("urh hp measure run")
    #
    #     self.adam_measure = fmeter.kernel().service('adam_relay')
    #     self.rotator_measure = fmeter.kernel().service('antenna_rotator')
    #     self.miki_measure = fmeter.kernel().service('miki_selector')
    #     self.esmb_measure = fmeter.kernel().service('esmb_urh')
    #
    #     result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
    #     edges = {'max': result_max, 'min': result_max - 120}
    #
    #     socket = fmeter.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         max=edges['max'],
    #         min=edges['min'],
    #
    #         # config=render_without_request('measurements/' + self.name + '/config_form_static.html', shift_number = self.SHIFT_NUMBER, measure_config=self.get_label_value_map())
    #     ))
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     self.sch_start = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
    #     self.sch_type = str(self.get_sch_type())  # TODO 2nd case parameter not accepted
    #
    #     # equipment.measure(self.equipment_params, self.adam_measure)
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params, self.adam_measure):
    #             chart_data = self.optimize_data_for_chart(row['result'])
    #             print('sweep' + str(row['sweep_time']))
    #             self.config['sweep_time'] = (row['sweep_time'])
    #             print('sweep after req' + str(self.config['sweep_time']))
    #             chart_data = dict(
    #                 data=chart_data,
    #                 labels=self.get_labels_for_chart(),
    #                 max=edges['max'],
    #                 min=edges['min'],
    #                 sweep_time=float(row['sweep_time']) * 1000)
    #             self.save_result(row, chart_data)
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data

        data_str=''.join(data['result'])

        #print('CURR data res:'+str(data_str))
        band = data['obw_data']['band']
        calc_cf = data['obw_data']['calc_cf']
        ch_power = data['obw_data']['ch_power']
        left_freq = data['obw_data']['left_freq']
        right_freq = data['obw_data']['right_freq']

        timestamp = datetime.fromtimestamp(data['time']).strftime('%Y-%m-%d %H:%M:%S')
        return [timestamp, band, calc_cf, ch_power, left_freq, right_freq, data['result']]

    def map_markers(self, index, marker):
        return [
            str(index),  # Index
            str(self._convert_data(self.strip_unit(marker['title']) / 1000)),  # Frekvencia
            str(self._convert_data(self.strip_unit(marker['label']))),  # Tererosseg
            str(marker['text']),  # Comment
        ]

    def generate_plot(self, measure_result: MeasureResult, ax):
        points = measure_result.visualization_data['chart']

        x_values = [self.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [self.get_representable_value(p['y'], measure_result.created_at) for p in points]

        ax.plot(x_values, y_values)

    def save_result(self, data, chart_data, additional_calculation):
        self.logger.info("%s saving results for run[%s]" % (self.name, self.measure_run_id))

        # FIXME: miért nem az entitás property-ja kodolja?
        measure_result = MeasureResult(
            created_at=datetime.now(),
            chart_data=jsonpickle.encode(chart_data),
            additional_calculation=additional_calculation,
            measure_run_id=self.measure_run_id,
        )

        # Processing raw data before commit to DB.
        data['result'] = ",".join([self._calculate_actual_value(
                                    k_factor=0,
                                    measure_result=measure_result,
                                    value=d) for d in data['result']])

        measure_result.results = jsonpickle.encode(data)

        db_session.add(measure_result)
        db_session.commit()

        return measure_result

    def get_agilent_selector(self):
        return fmeter.get_kernel().service('agilent_selector')