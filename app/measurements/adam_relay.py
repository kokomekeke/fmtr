import datetime
from statistics import median

from sqlalchemy import desc

from app.measurements.base import *
from app.models import Antenna


@kernel.service_decorator('adam_relay')
class MeasureServiceAdamRELAY(MeasureService):
    print("adam measure")
    SHIFT_NUMBER = 0
    name = 'adam_relay'
    measure_results = []
    amp_k_fact = 0

    equipment_param_keys = [
        'interval',
        'period',
        'ant_addr_f'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configin eq in adam" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['port_f'] = self.equipment_db.port

        print('configure the adam relay')

        # self.equipment_params['ant_addr_f']=
        print('act adam config:' + str(self.equipment_params))
        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        print("optimizing data for chart in esmb")
        data = kwargs['result'].strip("\r\n\t")

        return dict(
            x=datetime.datetime.fromtimestamp(float(row['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=self.do_calculation(data, 0, 0)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in adam")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(dataself, **kwargs):
        print("doing addtiional calculations in esmb")
        values = [d['y'] for d in kwargs['result']]

        min_value = min(values)
        max_value = max(values)

        calculation = {
            'min': "%.2f dBuV/m" % min_value,
            'max': "%.2f dBuV/m" % max_value,
            'median': "%.2f dBuV/m" % median(values),
            'range': "%.2f dBuV/m" % (max_value - min_value),
        }

        return calculation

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
            data=kwargs['chart'],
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
        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)

        # Update sweep_time from last result and conversion to second
        header_map['sweep_time']['value'] = measure_run.results.order_by(desc(MeasureResult.created_at)).first().data[
            'sweep_time']
        self._header_map_scale_divide(header_map, 'sweep_time', 1000, 3)

        # Resolve antenna entity
        header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name
        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]

    # def run(self):
    #     print("adam running measure")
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
    #             self.amp_k_fact = row['amp_k_fact']
    #             self.measure_results.append(self.optimize_data_for_chart(row))
    #             chart_data = dict(
    #                 data=self.measure_results,
    #                 labels=self.get_labels_for_chart(),
    #                 additional_calculation=LabelMap.get_label_value_map('additional_calculations',
    #                                                                     self.get_additional_calculation(
    #                                                                         self.measure_results))
    #             )
    #             self.save_result(row, chart_data)
    #             print('data for' + str(row))
    #             print(str(chart_data))
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #
    #     socket.emit('m_' + self.name + '_status', dict(status='stop'))
