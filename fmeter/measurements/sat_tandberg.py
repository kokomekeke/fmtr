from fmeter.common import Alert
from fmeter.measurements.base import *


# @kernel.service_decorator('sat_tandberg')
class MeasureServiceSATTandberg(MeasureService):

    DATA_PRECISION = 1

    SHIFT_NUMBER = 0
    name = 'sat_tandberg'
    measure_results = []

    equipment_param_keys = [

        'interval',
        'period',
        "symbol_rate_f",
        "fec_rate_f",
        "freq_set_f",
        "lnb_freq_f",
        "freq_search_range_f",
        "pol_select_f",
        "lnb_switch_f",
        "lnb_22khz_f",
        "spectr_sense_f",
        "inp_roll_off_f",
        "inp_mod_type_f",
        "input_no_f"

    ]

    export_type = 'SAT Tandberg'

    export_header_labelmap = 'sat_tandberg_export'
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'location_name': 1,
        'latitude': 2,
        'lnd_freq': 3,
        'level_units': 4,

    }

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
        Alert(
            name='chart_margin.y',
            min_param='min_limit_cnr_margin',
            max_param='max_limit_cnr_margin',
            wo_chart=True,
        ),
    ]

    def __init__(self, app=None):
        super().__init__(app=app, frontend_enabled=False)

    def config_equipment(self, config):

        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port
        self.min_limit = config['min_limit_f']
        self.max_limit = config['max_limit_f']
        #TODO lock request before measure

        super().config_equipment(self.equipment_params)

    @property
    def presentation(self):
        return [
            dict(
                id='chart1',
                result_name=self.client_result_name,
                data_key='data',
                labels_key='labels',
                title='Bemeneti szint',
                color='red',
                horizontal_title='Idő',
                vertical_title='Bemeneti szint [dBm]',
                vertical_unit='dBm'
            ),
            dict(
                id='chart2',
                result_name=self.client_result_name,
                data_key='data_cn',
                labels_key='labels',
                title='C/N',
                color='green',
                horizontal_title='Idő',
                vertical_title='C/N [dB]',
                vertical_unit='dB'
            ),
            dict(
                id='chart3',
                result_name=self.client_result_name,
                data_key='data_margin',
                labels_key='labels',
                title='C/N tartalék',
                color='blue',
                horizontal_title='Idő',
                vertical_title='C/N tartalék [dB]',
                vertical_unit='dB'
            ),
            dict(
                id='chart4',
                result_name=self.client_result_name,
                data_key='data_ber',
                labels_key='labels',
                title='BER',
                color='yellow',
                horizontal_title='Idő',
                vertical_title='BER',
                vertical_unit=''
            ),
        ]

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result']
        print('tandberg data:'+str(data))
        data_level = int(data['signal_level'])
        data_cn = int(data['cn_ratio'])
        data_margin = int(data['ebn_margin'])
        ber = float(data['ber'])
        print('curr ber:'+str(ber))

        data_limit_min = self.min_limit
        data_limit_max = self.max_limit

        return dict(
            chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_level, 0, 0)
            ),
            chart_cn=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_cn, 0, 0)
            ),
            chart_margin=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=self.do_calculation(data_margin, 0, 0)
            ),
            chart_limit_max=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_max
            ),
            chart_limit_min = dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_min
            ),
            chart_ber=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                y=ber
            )

        )

    def get_labels_for_chart(self):
        print("getting labels for chart in sat")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        data = kwargs['result']
        lock_state = str(data['lock_state'])

        if float(lock_state) == 2:
            lock_state_bool = ('Locked')
        else:
            lock_state_bool = ('Unlocked')
        signal_level = int(data['signal_level'])
        cn_ratio = int(data['cn_ratio'])  # / 100
        ebn_margin = int(data['ebn_margin'])  # / 100
        ber = int(data['ber'])
        '''
        values = [d['y'] for d in data]

        min_value = min(values)
        max_value = max(values)

        values_cn = [d['y'] for d in cn]

        min_value_cn = min(values_cn)
        max_value_cn = max(values_cn)
        '''
        calculation = dict(
            signal_level=signal_level,
            lock_state=lock_state_bool,
            cn_ratio=cn_ratio,
            ebn_margin=ebn_margin,
            ber=ber
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('signal_level').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('cn_ratio').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('ebn_margin').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('ber').set_value_from_owner().append() \
            .physical_value('lock_state').set_value_from_owner().append() \

        fmeter.get_kernel().app.logger.warning('Additional calculation %s' % calculation_representation_builder)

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
        
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            data_cn=self.session.data['chart_cn'],
            data_margin=self.session.data['chart_margin'],
            data_ber=self.session.data['chart_ber'],
            data_limit_max=self.session.data['chart_limit_max'],
            data_limit_min=self.session.data['chart_limit_min'],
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

    '''
    def run(self):
        print("sat running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = fmeter.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html', shift_number = self.SHIFT_NUMBER,measure_config=self.get_label_value_map())
        ))

        self.measure_results = []
        self.measure_cn=[]
        self.measure_margin=[]
        self.measure_input_level=[]


        equipment = self.get_equipment()  # type: Equipment

        try:
            for row in equipment.measure(self.equipment_params):
                print('meas res:'+str(self.measure_results))

                self.measure_results.append(self.optimize_data_for_chart(row))
                self.measure_cn.append(self.optimize_data_for_cn(row))
                self.measure_margin.append(self.optimize_data_for_margin(row))
                self.measure_input_level.append(self.optimize_data_for_input_level(row))

                print('jsonable res:'+str(self.measure_results))
                print('jsonable res:'+str(self.measure_cn))
                print('jsonable res:'+str(self.measure_margin))

                chart_data = dict(
                    data=self.measure_results
                    #data_cn=self.measure_cn,
                    #data_mg=self.measure_margin,
                    #labels=self.get_labels_for_chart(),
                    #additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation(row['sum_result'], self.measure_input_level, self.measure_cn))
                )
                self.save_result(row, chart_data, additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation(row['sum_result'], self.measure_input_level, self.measure_cn)))
                print('data for'+str(row['sum_result']))

                print(str(chart_data))
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
    '''

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)
        header_map['level_units'][
            'value'] = "Időbélyeg, Jelszint [dBm], CNR [dB], EBN tartalék [dB], BER"  # TODO all unit in urh "dBuV"

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result']['signal_level'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result']['cn_ratio'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=data['result']['ebn_margin'])]+ [self._calculate_value_exponential(
            # measure_result=measure_result,
            k_factor=k_factor,
            value=data['result']['ber'])]
