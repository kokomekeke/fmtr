import datetime

from app import render_without_request
from app.label_map import TypeLabelMap
from app.measurements.base import *
from app.common import Alert


@kernel.service_decorator('gps_request')
class MeasureServiceGPSRequest(MeasureService):
    # Data calculation precision
    DATA_PRECISION = 8

    SHIFT_NUMBER = 0
    name = 'gps_request'
    measure_results = []
    amp_k_fact = 0
    min_limit=0
    max_limit=2

    equipment_param_keys = [
        'interval',
        'period'
    ]

    alerts = [
        Alert(
            name='locked_level',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

    @property
    def horizontal_title(self):
        return 'Idő'

    @property
    def vertical_title(self):
        return 'Fok'

    def apply_horizontal_axis(self, figurine):
        figurine.autofmt_xdate()

    def apply_vertical_axis(self, figurine):
        pass

    def config_equipment(self, config):
        print("configin eq in gps"+str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.visa_addr

        try:
            self.min_limit = config['min_limit_f']
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit=0
            self.max_limit=2
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))


        super().config_equipment(self.equipment_params)

    @property
    def presentation(self):
        return [
            dict(
                id='chart',
                type='map',
                slug=self.name,
                result_name=self.client_result_name,
                handler_name=self.client_handler_name,
                data_key='data',
                labels_key='labels',
                horizontal_title=self.horizontal_title,
                vertical_title=self.vertical_title,
                additional_label=self.additional_label,
                horizontal_unit='s',
                vertical_unit='s',
            )
        ]

    def get_representable_value(self, value, time_zero=None):
        if isinstance(value, list):
            return ''.join(value)
        else:
            return super().get_representable_value(value, time_zero)

    def generate_export_from_marker(self, measure_result: MeasureResult):
        """
        Generate list if the markers.
        :param measure_result:
        :return:
        """
        markers_of_a_result = []
        for marker in measure_result.markers:
            if marker is not None:
                markers_of_a_result.append([
                    str(marker['text']),
                    str(marker['title']),
                    ''.join(marker['label'])  # TODO: megjavítani a #740-et és utána ezt normalizálni

                ])
        return markers_of_a_result

    def optimize_data_for_chart(self, **kwargs):
        super().optimize_data_for_chart(**kwargs)
        return dict(
            chart_e=self.optimize_data_for_width_chart(**kwargs),
            chart_n=self.optimize_data_for_height_chart(**kwargs)
        )

    def optimize_data_for_width_chart(self, **kwargs):
        print("optimizing data for chart in gps")
        data = kwargs['result_n'].strip("\r\n\t")
        # data=row

        print('gps data' + str(data))

        return dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=float(data)
        )

    def optimize_data_for_height_chart(self, **kwargs):
        print("optimizing data for chart in gps")
        data = kwargs['result_e'].strip("\r\n\t")
        # data=row

        print('gps data' + str(data))

        return dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime('%Y-%m-%d %H:%M:%S'),
            y=float(data)
        )

    def get_labels_for_chart(self):
        print("getting labels for chart in gps")
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        app.kernel().app.logger.warning("%s[%s] additional calculation" % (self.name, self.measure.name))
        app.kernel().app.logger.warning('Input: %s' % json.dumps(kwargs, indent=4, sort_keys=True))
        # values = [float(d['y']) for d in (self.session.data['chart_e'] + self.session.data['chart_n'])]
        #
        # min_value = min(values)
        # max_value = max(values)
        # median_value = median(values)
        # range_value = max_value - min_value
        #

        locked = TypeLabelMap('gps_locked').get_label(kwargs['locked'])

        calculation = dict(
            locked=locked,
            #     max=max_value,
            #     median=median_value,
            #     range=range_value
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation).physical_value(
            'locked').set_value_from_owner().append()
        # .physical_value('max').set_value_from_owner().set_unit(unit='dBuV/m').append() \
        # .physical_value('median').set_value_from_owner().set_unit(unit='dBuV/m').append() \
        # .physical_value('range').set_value_from_owner().set_unit(unit='dBuV/m').append()

        app.kernel().app.logger.warning('Output %s' % calculation_representation_builder)

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)
        return dict(
            labels=self.get_labels_for_chart(),
            config=render_without_request('measurements/' + self.name + '/config_form_static.html',
                                          shift_number=self.SHIFT_NUMBER,
                                          measure_config=self.get_label_value_map()),
            **base_kwargs
        )

    def map_end_status(self, **kwargs):
        base_kwargs = super().map_end_status(**kwargs)
        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)
        print('final displaying:' + str(self.session.data['chart_e'][0]))
        print('final displaying data:' + str(self.session.data['chart_n']))
        return dict(
            **kwargs,
            data=self.session.data['chart_e'],
            data_h=self.session.data['chart_n'],
            labels=self.get_labels_for_chart(),
        )

    def map_live_data(self, **kwargs):
        values_e = [float(d['y']) for d in self.session.data['chart_e']]
        values_n = [float(d['y']) for d in self.session.data['chart_n']]
        values=values_e+values_n
        #print('CURR min:'+str(min(values)))
        return dict(
            **kwargs,
            min=min(values),
            max=max(values),
        )

    def after_measure(self, **kwargs):
        locked = TypeLabelMap('gps_locked').get_label(kwargs['locked'])
        event = self.log_event(message='GPS kérés hibája "%s"' % locked)
        self.logger.warn(event)

    # def process(self, **kwargs):
    #     super().process(**kwargs)
    #     # Adatok mentése a sessionbe.
    #     self.session.tick(
    #         chart=self.session.data['data'],
    #         chart_h=self.session.data['data_h'],
    #     )

    # def run(self):
    #     print("gps running measure")
    #     # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
    #     try:
    #         self.measure_results_width = []
    #         self.measure_results_height = []
    #
    #         equipment = self.get_equipment()  # type: Equipment
    #
    #         for row in equipment.measure(self.equipment_params):
    #             print('.................................................')
    #             print(self.measure_results)
    #
    #             self.measure_results_width.append(self.optimize_data_for_width_chart(row))
    #             self.measure_results_height.append(self.optimize_data_for_height_chart(row))
    #             print('gps res h' + str(self.measure_results_height))
    #             print('gps res w' + str(self.measure_results_width))
    #
    #             min_value = min(self.measure_results_height, key=lambda point: point['x'])['x']
    #             max_value = max(self.measure_results_height, key=lambda point: point['x'])['x']
    #
    #             chart_data = dict(
    #                 data=self.measure_results_width,
    #                 data_h=self.measure_results_height,
    #                 time_point=row['time'],
    #                 labels=self.measure_results,
    #                 max=min_value,
    #                 min=max_value,
    #                 results=row,
    #
    #             )
    #             print('gps chart data' + str(chart_data))
    #             self.save_result(row, chart_data)
    #             socket.emit('m_' + self.name, chart_data)
    #             eventlet.sleep(0.001)
    #     except MeasureException as e:
    #         socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))
    #     finally:
    #         socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.visualization_data

        locked = TypeLabelMap('gps_locked').get_label(data['locked'])

        return [
            self._convert_timestamp(data['time']),
            locked,
            data['result_n'],
            data['result_e']
        ]

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun, antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure, antenna=antenna)
        return header_map

    def generate_plot(self, measure_result: MeasureResult, ax):
        super().generate_plot(measure_result, ax)

        points = measure_result.visualization_data['data_h']

        x_values = [self.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [self.get_representable_value(p['y'], measure_result.created_at) for p in points]

        ax.plot(x_values, y_values)




