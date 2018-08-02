from app.measurements.base import *
import app
import eventlet
import datetime
from statistics import median
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('miki_selector')
class MeasureServiceMikiSELECTOR(MeasureService):
    SHIFT_NUMBER = 0
    name = 'miki_selector'
    measure_results = []

    equipment_param_keys = [
        'interval',
        'period',
        'ant_addr_first_f',
        'ant_addr_second_f',
        'ant_addr_third_f',
        'inst_addr_first_f',
        'inst_addr_second_f',
        'inst_addr_third_f'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_miki_f'] = self.equipment_db.ip_addr
        super().config_equipment(self.equipment_params)

    @property
    def horizontal_title(self):
        return 'Idő'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    @property
    def vertical_title(self):
        return ''

    def apply_vertical_axis(self, figurine):
        pass

    def optimize_data_for_chart(self, **kwargs):
        data = kwargs['result'].strip("\r\n\t")

        return dict(chart=dict(
            x=datetime.datetime.fromtimestamp(float(kwargs['time'])).strftime(self.TIMESTAMP_FORMAT),
            y=self.do_calculation(data, 0, 0)
        ))

    def get_labels_for_chart(self):
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        calculation = dict()
        calculation_representation_builder = self.create_additional_calculation_builder(calculation)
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
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        return self.map_chart_data(**kwargs)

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

    # def optimize_data_for_chart(self, row):
    #     print("optimizing data for chart in miki")
    #     data = row['result'].strip("\r\n\t")
    #
    #     return dict(
    #         x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
    #         y=self.do_calculation(data,0,0)
    #     )
    #
    # def get_labels_for_chart(self):
    #     print("getting labels for chart in esmb")
    #     # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
    #     return []
    #
    # @staticmethod
    # def get_additional_calculation(data):
    #     print("doing addtiional calculations in miki")
    #     values = [d['y'] for d in data]
    #
    #     min_value = min(values)
    #     max_value = max(values)
    #
    #     calculation = {
    #         'min': "%.2f dBuV/m" % min_value,
    #         'max': "%.2f dBuV/m" % max_value,
    #         'median': "%.2f dBuV/m" % median(values),
    #         'range': "%.2f dBuV/m" % (max_value - min_value),
    #     }
    #
    #     return calculation
    #
    # def run(self):
    #     print("esmb urh running measure")
    #     # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
    #
    #     socket = app.kernel().socketio
    #     socket.emit('m_' + self.name + '_status', dict(
    #         status='start',
    #         labels=self.get_labels_for_chart(),
    #         config=render_without_request('measurements/' + self.name + '/config_form_static.html', shift_number = self.SHIFT_NUMBER,
    #                                       measure_config=self.get_label_value_map())
    #     ))
    #
    #     self.measure_results = []
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params):
    #             self.measure_results.append(self.optimize_data_for_chart(row))
    #             chart_data = dict(
    #                 data=self.measure_results,
    #                 labels=self.get_labels_for_chart(),
    #                 additional_calculation=LabelMap.get_label_value_map('additional_calculations',
    #                                                                     self.get_additional_calculation(
    #                                                                         self.measure_results))
    #             )
    #             self.save_result(row, chart_data)
    #             print('data for' + str(chart_data))
    #             print(str(chart_data))
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))
