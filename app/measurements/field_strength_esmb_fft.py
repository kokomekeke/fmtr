from app.common import Alert
from app.measurements.base import *
from app.models import Antenna, Measure
from app.models import Equipment as Equipment_db
from equipments.equipment_base import Equipment


@kernel.service_decorator('field_strength_esmb_fft')
class MeasureServiceFieldStrengthESMBFFT(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 6
    SHIFT_NUMBER = 120
    name = 'field_strength_esmb_fft'
    # frekvencia, ami ahhoz kell hogy az fft diagramját az adott if hez viszonyított frekvenciával shifteljük elv
    FREQ_FFT = 75000
    esmb_measure = None
    alert_status = 'Normal'
    seek_level = 0
    NO_VAL=800

    equipment_param_keys = [
        'frequency_f',
        'avg_no_f',
        'avg_mode_f',
        'span_f',
        'window_f',
        'obw',
        # 'bw_f',
        'start_f',
        'stop_f',
        'no_val_f',
        # 'delay_time',
        'esmb_fft_mixer',
        # 'gpib_addr_f'
        'det_f',
        'receiver_frequency_f',
        'dem_f',
        'bw_f',
        'divider_f',
        'meas_time_f'
    ]

    time_key = 'avg_no_f'

    export_type = 'FFTSPECTRUM'
    export_header_order_map = {
        'export_type': 0,
        'date': 1,
        'location_name': 1,
        'latitude': 2,
        'longitude': 3,
        'frequency_f': 4,
        'freq_fft_f': 5,
        'span_f': 6,
        'window_f': 7,
        'no_val_f': 8,
        'start_f': 9,
        'stop_f': 10,
        'avg_no_f': 11,
        'avg_mode_f': 12,
        'antenna': 13,
        'k_factor': 14,
        'level_units': 15,
        'bw_f': 16,
        'interval': 17,
        'delay_time': 18,

        'det_f': 19,
        'period': 20,
        'dem_f': 21,
        'divider_f': 22,
        'meas_time_f': 23,
        # 'ip_addr_f': 24,
        # 'port_f': 25,
        'obw': 26,
        'esmb_fft_mixer': 27,

        'gpib_addr_f': 28,
    }

    alerts = [
        Alert(
            name='highest.seek_level',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def resolve_minor_configurations(self, run: MeasureRun):
        """
        A seged meres konfiguraciojanak feloldasa
        :param run:
        :return:
        """
        #print('ESMB-FFT CURR dam conf:' + str(run.measure.configuration))
        if 'esmb_id' in run.measure.configuration:
            run.measure.esmb_measure = db_session.query(Measure).get(run.measure.configuration['esmb_id'])

    @property
    def additional_label(self):
        #TODO returns smtg extra
        return self.equipment_params['frequency_f']

    @property
    def horizontal_title(self):
        return 'Frekvencia [Hz]'

    @property
    def vertical_title(self):
        return 'Térerősség [dBuV/m]'


    def apply_horizontal_axis(self, figurine):
        pass

    def apply_vertical_axis(self, figurine):
        pass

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
                horizontal_title=self.horizontal_title,
                vertical_title=self.vertical_title,
                # horizontal_unit='s',
                # vertical_unit='s',
            )
        ]

    def config_equipment(self, config):
        self.config = config
        self.config['no_val_f']=self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.visa_addr
        try:
            self.min_limit = config['min_limit_f'] #todo adaptive handling
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=-60
            self.max_limit=150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        self.additional_inst_id = 4  # Additional eq address
        additional_eq_db = db_session.query(Equipment_db).get(int(self.additional_inst_id))  #

        self.equipment_params['ip_addr_f'] = additional_eq_db.visa_addr

        try:
            self.equipment_params['ch_selector_f'] = 'A'#self.config['ch_selector_f']
        except:
            self.equipment_params['ch_selector_f'] ='A'
        #print('act db:' + str(additional_eq_db))

        self.logger.info("full esmb fft config:" + str(self.config))

        # TODO: recheck
        self.equipment_params['delay_time'] = 5  # self.config['interval'] + 5
        self.equipment_params['esmb_fft_mixer'] = GlobalVar.get(key='esmb_fft_mixer').value
        self.equipment_params['esmb_fft_freq_error'] = GlobalVar.get(key='esmb_fft_freq_error').value
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        # print('during the esmb_fft conf')
        super().config_equipment(self.equipment_params)
        #print('finished the esmb_fft conf')

    def tolerance_decision(self, **kwargs):
        # TODO decide by whole span max, looking for the max
        self.seek_level = float(round(kwargs['highest']['seek_level'], 2))
        #print('data from fft:' + str(self.seek_level))

        # TODO do dBuV/m calculation, use seek level!!!!

        if ((self.seek_level) > (self.max_limit)):
            self.alert_status = 'Over'
        elif ((self.seek_level) < (self.min_limit)):
            self.alert_status = 'Under'
        else:
            self.alert_status = 'Normal'

        # TODO give the parameter to the gui
        self.logger.warning("%s actual alert" % (self.alert_status))

        return str(self.alert_status)

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result']
        # TODO handle not accetable data, here we can handle the exception
        self.logger.debug('act data:' + str(data))
        self.logger.debug('act data len:' + str(data))
        data_len = len(data)

        self.calculate_chunk_len(data_len)
        # obj = self.esmb_conf
        norm_form = int((self.config['receiver_frequency_f']))
        self.esmb_freq = int(norm_form)
        start = float(self.esmb_freq) - (float(self.config['span_f']) / 2)
        step = float(float(self.config['span_f']) / (data_len-1))

        self.amp_k_fact = kwargs['amp_k_fact']
        self.current_mixer_k_factor = self.equipment_params['esmb_fft_mixer']
        self.antenna_factor = self.equipment_params['k_factor']

        self.obw_left_corr=round(kwargs['obw_data']['left_freq'], 6) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error']
        self.obw_right_corr=round(kwargs['obw_data']['right_freq'], 6) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error']
        #print('diagram left freq:'+str(self.obw_left_corr))
        #print('diagram right freq:' + str(self.obw_right_corr))


        obw_data=[]
        chart_data = []
        chart_limit_min_data = []
        chart_limit_max_data = []
        index = 0

        self.antenna_factor = self.equipment_params['k_factor']
        self.logger.debug('actual antenna factor:' + str(self.antenna_factor))
        self.logger.debug('actual data for process:' + str(data))

        if data_len < self.data_target_len * 2:
            print('curr incoming data len:'+str((data)))
            for v in data:
                k_factor = self.antenna_factor + self.amp_k_fact + self.current_mixer_k_factor

                current_x = (start + (step * index))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x - self.equipment_params['esmb_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,
                    #x=current_x,
                    y=self.do_calculation(
                        value=v,
                        k_factor=k_factor,  # TODO get the k_fact and amp_k_fact
                        #k_factor=0,
                        shift_number=self.SHIFT_NUMBER),
                        #shift_number=0),
                ))
                chart_limit_min_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.min_limit
                ))
                chart_limit_max_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.max_limit
                ))
                if (float(frequency_corrected_current_x)>=self.obw_left_corr and ((float(frequency_corrected_current_x))<=self.obw_right_corr)):
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.max_limit
                    ))
                else:
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.min_limit
                    ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                current_esmb_amp_k_fact = self.amp_k_fact
                current_mixer_k_factor = self.equipment_params['esmb_fft_mixer']

                k_factor = self.antenna_factor + self.amp_k_fact + self.equipment_params[
                    'esmb_fft_mixer']
                # k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor

                current_x = (start + (step * index * self.config['data_chunks_len']))
                # Frekvencia korrekció a kimért változóból
                frequency_corrected_current_x = current_x - self.equipment_params['esmb_fft_freq_error']

                chart_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.do_calculation(
                        value=max([float(i) for i in chunk]),
                        k_factor=self.antenna_factor + self.amp_k_fact + self.equipment_params['esmb_fft_mixer'],
                        # k_factor=current_esmb_k_factor + current_esmb_amp_k_fact + current_mixer_k_factor,
                        shift_number=self.SHIFT_NUMBER),
                ))
                chart_limit_min_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.min_limit
                ))
                chart_limit_max_data.append(dict(
                    x=frequency_corrected_current_x,
                    y=self.max_limit
                ))
                if (float(frequency_corrected_current_x)>=(self.obw_left_corr)) and ((float(frequency_corrected_current_x))<=self.obw_right_corr):


                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.max_limit
                    ))
                else:
                    obw_data.append(dict(
                        x=frequency_corrected_current_x,
                        y=self.min_limit
                    ))

                index += 1

        self.logger.debug('curr step:'+str(step)+'end index:'+str(index)+'curr chart data:'+str(chart_data))

        return dict(chart=chart_data, chart_limit_min=chart_limit_min_data, chart_limit_max=chart_limit_max_data, chart_obw=obw_data)

    def get_additional_calculation(self, **kwargs):
        self.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        self.logger.debug('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        self.logger.warning("%s[%s] additional calculation seek freq corrected" % (self.name, self.measure.name)+str(kwargs['seek_freq']))

        calculation = dict(
            # freq_error=self.equipment_params['esmb_fft_freq_error'],
            #seek_freq=kwargs['seek_freq']+float(self.equipment_params['esmb_fft_freq_error']),
            left_freq=round(((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error']),3),
            right_freq=round(((kwargs['obw_data']['right_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error']),3),
            obw=round(((kwargs['obw_data']['right_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error'])-((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)) - self.equipment_params['esmb_fft_freq_error']),3),
            seek_freq=round(kwargs['seek_freq'], 3),
            seek_level=round(kwargs['seek_level'],2),
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('seek_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('seek_level').set_value_from_owner().set_unit(unit='dBuV/m').append()\
            .physical_value('left_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('right_freq').set_value_from_owner().set_unit(unit='Hz').append() \
            .physical_value('obw').set_value_from_owner().set_unit(unit='Hz').append()

        self.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        # self.esmb_measure = app.kernel().service('field_strength_esmb')
        self.result_max = self.SHIFT_NUMBER + float(self.equipment_params['k_factor']) + float(
            0) + self.equipment_params['esmb_fft_mixer']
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
        right_freq = round((kwargs['obw_data']['right_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)),3)
        left_freq = round((kwargs['obw_data']['left_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)),3)
        seek_freq = round((kwargs['highest']['seek_freq']) - (self.config['frequency_f'] - float(self.esmb_freq)),3)

        # Frekvencia korrekció a kimért változóból
        frequency_corrected_left_freq = left_freq - self.equipment_params['esmb_fft_freq_error']
        frequency_corrected_right_freq = right_freq - self.equipment_params['esmb_fft_freq_error']
        frequency_corrected_seek_freq = seek_freq - self.equipment_params['esmb_fft_freq_error']
        #print('corrected OBW value left:'+str(frequency_corrected_left_freq))
        #print('corrected OBW value right:' + str(frequency_corrected_left_freq))
        self.logger.info('ESMB-FFT corrected OBW value left:' + str(frequency_corrected_left_freq))
        self.logger.info('ESMB-FFT corrected OBW value right:' + str(frequency_corrected_right_freq))

        return dict(
            **kwargs,
            data=kwargs['chart'],
            labels=self.get_labels_for_chart(),


            seek_level=round(kwargs['highest']['seek_level'], 2),
            seek_freq=frequency_corrected_seek_freq,

            right_freq=frequency_corrected_right_freq,
            left_freq=frequency_corrected_left_freq,
            obw=frequency_corrected_right_freq-frequency_corrected_left_freq,
            data_limit_max=kwargs['chart_limit_max'],
            data_limit_min=kwargs['chart_limit_min'],
            alert=self.alert_status,
            obw_curve=kwargs['chart_obw'],
            band=round(kwargs['obw_data']['band'], 3),
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in kwargs['chart']]
        self.logger.debug('current values:' + str(values))
        print('fft current values:' + str(values))
        return dict(
            **kwargs,
            min=min(values),
            max=max(values),
        )

    def run(self):

        self.esmb_measure = None
        equipment = self.get_equipment()  # type: Equipment
        return equipment.measure(self.equipment_params, self.esmb_measure)

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)

        #TODO do it in general!!
        header_map['frequency_f']['value'] = str(header_map['frequency_f']['value'])+" Hz"
        header_map['span_f']['value'] = str(header_map['span_f']['value'])+" Hz"
        header_map['bw_f']['value'] = str(header_map['bw_f']['value'])+" Hz"
        header_map['meas_time_f']['value'] = str(header_map['meas_time_f']['value'])+" ms"
        header_map['obw']['value'] = str(header_map['obw']['value'])+" %"
        header_map['interval']['value'] = str(header_map['interval']['value']) + " s"
        #header_map['obw']['value'] = str(header_map['obw']['value']) + " %"

        #print('esmb fft header map:'+str(header_map))

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.visualization_data
        print('CURR vis data:'+str(data['left_freq']))
        print('CURR vis data:' + str(data['right_freq']))

        return [
                   self._convert_timestamp(data['time']),
                   self._convert_data_safe(data, 'seek_freq'),
                   self._convert_data_safe(data, 'seek_level'),
                   self._convert_data_safe(data, 'right_freq'),
                   self._convert_data_safe(data, 'left_freq'),
                   self._convert_data_safe(data, 'obw'),
               ] + [d['y'] for d in data['chart']]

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