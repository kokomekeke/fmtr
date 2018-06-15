from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median

from app.models import Antenna
from equipments.equipment_base import Equipment
from app import render_without_request




@kernel.service_decorator('sat_tandberg')
class MeasureServiceSATTandberg(MeasureService):
    print("sat measure")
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

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin tandberg"+str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port


        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, row):
        data = row['sum_result']
        data = float(data['signal_level'])

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data
        )

    def optimize_data_for_cn(self, row):
        data = row['sum_result']
        data=float(data['cn_ratio'])/100


        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data
        )

    def optimize_data_for_margin(self, row):
        data = row['sum_result']
        data=float(data['ebn_margin'])/100


        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data
        )

    def optimize_data_for_input_level(self, row):
        data = row['sum_result']
        data=data['signal_level']


        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=data
        )


    def get_labels_for_chart(self):
        print("getting labels for chart in sat")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []


    def get_additional_calculation(self, data, input_level, cn):
        print("doing addtiional calculations in sat"+str(data))
        cn_ratio = float((data['cn_ratio'])/100)
        signal_level = float(data['signal_level'])
        ebn_margin = float((data['ebn_margin'])/100)
        ber =float( data['ber'])


        #data=[{'y': 57.1, 'x': '2018-04-17 19:12:08'}, {'y': 57.2, 'x': '2018-04-17 19:12:09'}, {'y': 57.0, 'x': '2018-04-17 19:12:10'}, {'y': 56.9, 'x': '2018-04-17 19:12:11'}, {'y': 57.0, 'x': '2018-04-17 19:12:12'}, {'y': 56.9, 'x': '2018-04-17 19:12:13'}]
        data=input_level
        values = [d['y'] for d in data]

        min_value = min(values)
        max_value = max(values)

        values_cn = [d['y'] for d in cn]

        min_value_cn = min(values_cn)
        max_value_cn = max(values_cn)

        calculation = {

            'min': min_value,
            'max': max_value,
            'median': median(values),
            'range': (max_value - min_value),
            'min_cn': min_value_cn,
            'max_cn': max_value_cn,
            'median_cn': median(values_cn),
            'range_cn': (max_value_cn - min_value_cn),
            'cn_ratio': cn_ratio,
            'signal_level': signal_level,
            'ebn_margin': ebn_margin,
            'ber': ber,


        }

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('signal_level').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('max').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('median').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('min').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('range').set_value_from_owner().set_unit(unit='dBm').append() \
            .physical_value('cn_ratio').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('max_cn').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('median_cn').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('min_cn').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('range_cn').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('ebn_margin').set_value_from_owner().set_unit(unit='dB').append() \
            .physical_value('ber').set_value_from_owner().set_unit(unit='').append() \

        app.kernel().app.logger.warning('Additional calculation %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def run(self):
        print("sat running measure")
        # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK

        socket = app.kernel().socketio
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
                    data=self.measure_results,
                    data_cn=self.measure_cn,
                    data_mg=self.measure_margin,
                    labels=self.get_labels_for_chart(),
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation(row['sum_result'], self.measure_input_level, self.measure_cn))
                )
                self.save_result(row, chart_data)
                print('data for'+str(row['sum_result']))

                print(str(chart_data))
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))


    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun, antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure, antenna=antenna)


        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,

            value=d) for d in data['result']]
