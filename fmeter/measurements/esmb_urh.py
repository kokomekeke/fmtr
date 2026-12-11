
from fmeter.common import Alert
from fmeter.measurements.base import *
from fmeter.models import Antenna
from fmeter.models import Equipment as Equipment_db
from fmeter.label_map import TypeLabelMap
from statistics import median
import numpy as np


class MeasureServiceEsmbURH(MeasureService):
    SHIFT_NUMBER = 0
    ADDITIONAL_CALCULATION_PRECISION = 1
    name = 'esmb_urh'
    measure_results = []
    amp_k_fact = 0

    equipment_param_keys = [
        'det_f',
        'interval',
        'period',
        'frequency_f',
        'dem_f',
        'bw_f',
        'divider_f',
        'meas_time_f',
        'rot_req_f',
        'agilent_req_f',
    ]

    export_type = 'Field strength'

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

    def __init__(self, app=None):
        super().__init__(app=app,frontend_enabled=False)

    alerts = [
        Alert(
            name='chart.y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    @property
    def horizontal_title(self):
        return 'Idő [s]'

    @property
    def vertical_title(self):
        return 'Jelszint [dBuV]'


    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()



    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):
        print("configin eq in esmb" + str(config))
        self.config = config
        # self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params = {}
        for key in self.equipment_param_keys:
            if key == 'agilent_req_f':
                self.equipment_params[key] = self.config.get(key, False)
            else:
                self.equipment_params[key] = self.config[key]
        self.equipment_params['ip_addr_esmb_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_esmb_f'] = self.equipment_db.port
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.min_limit = config['min_limit_f']
        self.max_limit = config['max_limit_f']
        '''
        # -----------------------Adam relay--------------------------------------#
        self.adam_relay_inst_id = 13  # Additional eq address
        adam_relay_eq_db = db_session.query(Equipment_db).get(int(self.adam_relay_inst_id))  #

        self.equipment_params['ip_addr_adam_f'] = adam_relay_eq_db.ip_addr
        self.equipment_params['port_adam_f'] = adam_relay_eq_db.port
        '''
        # ----------------------Miki selector
        # self.miki_selector_inst_id = 12  # Additional eq address
        # miki_selector_eq_db = db_session.query(Equipment_db).get(int(self.miki_selector_inst_id))  #
        #
        # self.equipment_params['gpib_addr_miki_f'] = miki_selector_eq_db.ip_addr

        # ----------------------Agilent selector
        self.agilent_selector_inst_id = 20  # Additional eq address
        agilent_selector_eq_db = db_session.query(Equipment_db).get(int(self.agilent_selector_inst_id))  #

        self.equipment_params['serial_addr_f'] = agilent_selector_eq_db.ip_addr

        # -------------------Antenna rotator
        self.antenna_rotator_inst_id = 11  # Additional eq address
        antenna_rotator_eq_db = db_session.query(Equipment_db).get(int(self.antenna_rotator_inst_id))  #

        self.equipment_params['port_rotator_f'] = db_session.query(Equipment_db).get(self.antenna_rotator_inst_id).peeled_addr

        print('rot port:'+str(self.equipment_params['port_rotator_f']))
        # -------------------End of Additional instrument params-------------------------------------------#




        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        print("optimizing data for chart in ant rot")
        data = kwargs['result'].strip("\r\n\t")
        data_limit_min = self.min_limit
        data_limit_max = self.max_limit
        bandw = kwargs['bandw']
        offset_freq = kwargs['offset_freq']


        return dict(
            chart=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(data, 0, 0)
            ),
            chart_offset_freq=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(offset_freq, 0, 0)
            ),
            chart_bandw=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=self.do_calculation(bandw, 0, 0)
            ),
            chart_limit_max=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_max
            ),
            chart_limit_min=dict(
                x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
                y=data_limit_min
            )
        )


    def get_labels_for_chart(self):
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        print("doing addtiional calculations in ant rot")
        level =  float(kwargs['result'])
        bandw = kwargs['bandw']
        offset_freq = kwargs['offset_freq']

        values = [float(d['y']) for d in self.session.data['chart']]
        offset_freq_values = [float(d['y']) for d in self.session.data['chart_offset_freq']]
        bandw_values = [float(d['y']) for d in self.session.data['chart_bandw']]

        min_value = min(values)
        max_value = max(values)
        median_value = median(values)
        range_value = max_value - min_value
        bandw_avg=np.sum(bandw_values)/len(bandw_values)
        offset_freq_avg=np.sum(offset_freq_values)/len(offset_freq_values)


        calculation = dict(

            result=level,
            bandw=bandw,
            offset_freq=offset_freq,
            esmb_median=median_value,
            offset_freq_avg=offset_freq_avg,
            bandw_avg=bandw_avg


        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('result').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('esmb_median').set_value_from_owner().set_unit(unit='dBuV').append() \
            .physical_value('bandw').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('offset_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('bandw_avg').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('offset_freq_avg').set_value_from_owner().set_unit(unit='Hz').append()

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
        #super().map_chart_data(**kwargs)
        #print('act data to chart esmb urh:' + str(self.session.data))
        return dict(
            **kwargs,
            data=self.session.data['chart'],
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
            header_map['level_units']['value'] = "Időbélyeg, Jelszint [dBuV],  Frekvencia eltérés [Hz], Sávszélesség [Hz]" #TODO all unit in urh "dBuV"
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
            value=data['result'])]+[data['offset_freq']]+[data['bandw']]
            #+[self._calculate_actual_value(
            #measure_result=measure_result,
            #k_factor=k_factor,
            #value=data['median'])]




    #
    # def optimize_data_for_chart(self, row):
    #     print("optimizing data for chart in esmb")
    #     data = row['result'].strip("\r\n\t")
    #
    #     return dict(
    #         x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
    #         y=self.do_calculation(data, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
    #     )
    #
    # def get_labels_for_chart(self):
    #     print("getting labels for chart in esmb")
    #     # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
    #     return []
    #
    # def get_additional_calculation(self, data, foffset, bandw):
    #     print("doing addtiional calculations in esmb")
    #
    #     print('data to calculate:'+str(data))
    #
    #     values = [d['y'] for d in data]
    #
    #     min_value = min(values)
    #     max_value = max(values)
    #
    #     calculation = {
    #         'min': min_value,
    #         'max': max_value,
    #         'median': median(values),
    #         'range': (max_value - min_value),
    #         'offset_frequency': foffset,
    #         'bandw': bandw,
    #
    #     }
    #
    #     calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
    #         .physical_value('meas_name_0').set_value('ESMB mérési adatok:').append() \
    #         .physical_value('max').set_value_from_owner().set_unit(unit='dBuV').append() \
    #         .physical_value('median').set_value_from_owner().set_unit(unit='dBuV').append() \
    #         .physical_value('min').set_value_from_owner().set_unit(unit='dBuV').append() \
    #         .physical_value('range').set_value_from_owner().set_unit(unit='dBuV').append() \
    #         .physical_value('offset_frequency').set_value_from_owner(muliply=0.001).set_unit(unit='kHz').append() \
    #         .physical_value('bandw').set_value_from_owner(muliply=0.001).set_unit(unit='kHz').append()
    #
    #     fmeter.kernel().fmeter.logger.warning('Additional calculation %s' % calculation_representation_builder)
    #
    #     return calculation_representation_builder.build()
    #
    # def run(self):
    #     print("esmb running measure")
    #     # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
    #     self.miki_measure = fmeter.kernel().service('miki_selector')
    #
    #     self.rotator_measure = fmeter.kernel().service('antenna_rotator')
    #
    #     rot_status = self.rotator_measure.rot_status
    #     print('act rot status:' + str(rot_status))
    #
    #     while rot_status == False:
    #         rot_status = self.rotator_measure.rot_status
    #         print('act rot status:' + str(rot_status))
    #
    #         time.sleep(1)
    #
    #     socket = fmeter.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         labels=self.get_labels_for_chart(),
    #         config=render_without_request('measurements/' + self.name + '/config_form_static.html',
    #                                       shift_number=self.SHIFT_NUMBER,
    #                                       measure_config=self.get_label_value_map())
    #     ))
    #
    #     self.measure_results = []
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params):
    #             self.amp_k_fact = row['amp_k_fact']
    #             self.offset_freq = row['offset_freq']
    #             self.bandw = row['bandw']
    #             self.measure_results.append(self.optimize_data_for_chart(row))
    #
    #             calculation = self.get_additional_calculation(self.measure_results, self.offset_freq, self.bandw)
    #             readable_calculation = LabelMap.get_label_value_map('additional_calculations', calculation)
    #
    #             chart_data = dict(
    #                 data=self.measure_results,
    #                 labels=self.get_labels_for_chart(),
    #                 additional_calculation=readable_calculation
    #             )
    #
    #             self.save_result(row, chart_data)
    #             print('data for' + str(row))
    #             print(str(chart_data))
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))
    #
    # def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
    #     header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)
    #
    #     header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name
    #
    #     return header_map
    #
    # def generate_export_item(self, measure_result: MeasureResult, k_factor):
    #     data = measure_result.data
    #     return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
    #         measure_result=measure_result,
    #         k_factor=k_factor,
    #         value=data['result'])]
