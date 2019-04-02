from app.measurements.base import *
from app.models import Equipment as Equipment_db


@kernel.service_decorator('antenna_rotator')
class MeasureServiceAntennaROTATOR(MeasureService):
    print("antenna measure")
    SHIFT_NUMBER = 0
    name = 'antenna_rotator'
    measure_results = []
    amp_k_fact = 0
    rot_status = False

    # Filetype field of the export header
    export_type = 'FIELD_STRENGTH'
    # Input parameter list which NOT populated in export header
    export_header_keys_blacklist = [
        'interval',
        'bw_f'
    ]
    export_header_labelmap = 'antenna_rotator_export'
    # Exported parameter order override
    export_header_order_map = {
        'export_type': 0,
        'act_pos_f': 1,

    }

    equipment_param_keys = [
        'interval',
        'period',
        'set_pos_f'
    ]

    def __init__(self):
        super().__init__(frontend_enabled=False)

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

    def config_equipment(self, config):
        print("configin eq in ant rot" + str(config))
        self.config = config
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['port_rotator_f'] =db_session.query(Equipment_db).get(self.equipment_db.id).peeled_addr

        super().config_equipment(self.equipment_params)

        self.rot_status = True
        print('config rot succeded')
        time.sleep(2)
        self.rot_status = False

    def optimize_data_for_chart(self, **kwargs):
        print("optimizing data for chart in ant rot")
        rotator_coeff = kwargs['result']
        rotator_start = kwargs['rotator_start']
        #print('curr rotator start:'+str(rotator_start))
        self.save_globals(rotator_start=rotator_start)
        self.save_globals(rotator_coeff=rotator_coeff)  # put rotator correction value into globvar
        data = kwargs['result'].strip("\r\n\t")

        return dict(chart=dict(
            x=datetime.fromtimestamp(float(kwargs['time'])).strftime(self.TIMESTAMP_FORMAT),
            y=self.do_calculation(data, 0, 0)
        ))

    def get_labels_for_chart(self):
        # TODO időintervallumot be kell lőni (indítástól meas timeig) és visszaadni a chartnak
        return []

    def get_additional_calculation(self, **kwargs):
        print("doing addtiional calculations in ant rot")

        calculation = dict()

        calculation_representation_builder = self.create_additional_calculation_builder(calculation)

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):
        calculation = dict()

        indocator_representation_builder = self.create_additional_calculation_builder(calculation)

        return indocator_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

        return dict(
            **base_kwargs
        )

    def map_chart_data(self, **kwargs):
        super().map_chart_data(**kwargs)


        print('CURR rot data:'+str(self.session.data['chart']))
        return dict(
            **kwargs,
            data=self.session.data['chart'],
            labels=self.get_labels_for_chart()

        )

    def map_live_data(self, **kwargs):
        #values = [float(d['y']) for d in self.session.data['chart']]
        return dict(
            **kwargs,
            #min=min(values),
            #max=max(values),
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

    # def run(self):
    #     print("ant rot running measure")
    #     # NEM KELL GRAFIKON MIN MAX, UGRALOSAN KERIK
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
    #     self.measure_results = []
    #
    #     equipment = self.get_equipment()  # type: Equipment
    #
    #     try:
    #         for row in equipment.measure(self.equipment_params):
    #             self.measure_results.append(self.optimize_data_for_chart(row))
    #             print('rotator datas:' + str(row))
    #             chart_data = dict(
    #                 data=self.measure_results,
    #                 labels=self.get_labels_for_chart(),
    #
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
