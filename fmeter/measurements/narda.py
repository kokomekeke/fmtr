from fmeter.common import ArrayAlert
from fmeter.measurements.base import *
from fmeter.models import Antenna


class MeasureServiceNarda(MeasureService):
    name = 'narda'

    equipment_param_keys = [
        'start_f',
        'stop_f',
        'rbw_f',
        'vbw_f',
        'vbw_mode_f',
        'avg_f',
        'interval',
        'period',
        'avg_mode_f',
        'avg_f',
        'avg_time_f',
        'ref_level_f',
        'tracemode_f',
        'det_f',
        'no_val_f'
    ]

    export_type = 'BANDSCAN'
    export_header_labelmap = 'narda_export'
    export_header_keys_blacklist = [
        'period',
        'auto_export',
        'avg_f',
        'avg_mode_f',
        'avg_stat',
        'avg_time_f',
        'interval',
        'ip_addr_f',
        'k_factor',
        'port_f',
        'ref_level_f',
        'tracemode_f',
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
        'antenna': 6,
        'rbw_f': 7,
        'level_units': 8,
        'date': 9,
        'no_val_f': 10,
        'sweep_time': 11,
        'det_f': 12
    }

    alerts = [
        ArrayAlert(
            name='data',
            suffix='y',
            min_param='min_limit_f',
            max_param='max_limit_f'
        ),
    ]

    def __init__(self, app=None, equipment_entity=None):
        super().__init__(app=app, frontend_enabled=False, equipment_entity=equipment_entity)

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
        self.logger.info("Configure equipment %s: %s" % (self.name, str(config)))
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}
        self.equipment_params['ip_addr_f'] = self.equipment_db.visa_addr

        # Center frequency is good enough for K factor calculation
        center_f = (float(config['start_f']) + float(config['stop_f'])) / 2
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(
            self.config['antenna']
        ).calculate_precise_k_factor(center_f)

        # self.equipment_params['start_time']=self.get_schedule()
        # self.equipment_params['schedule_type']=self.get_sch_type()
        # print('ez a tipus'+str(self.get_sch_type()))
        try:
            self.min_limit = config['min_limit_f']
            self.max_limit = config['max_limit_f']
        except KeyError:
            self.min_limit = -60
            self.max_limit = 150
            self.logger.error("%s[%s] Limit error" % (self.name, self.measure.name))

        super().config_equipment(self.equipment_params)

    def optimize_data_for_chart(self, **kwargs):
        # row = row.strip("\r\n\t")
        # data = row.split(',')
        data = kwargs['result']
        #print('curr data:'+str(data))
        self.config['no_val_f'] = data_len = int(len(data))
        self.calculate_chunk_len(data_len)

        start = float(self.config['start_f'])
        step = self.config['step']

        chart_data = []

        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                chart_data.append(dict(
                    x=(start + (step * index)),
                    y=self.do_calculation(v, self.equipment_params['k_factor'], self.SHIFT_NUMBER)
                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                chart_data.append(dict(
                    x=(start + (step * index * self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]), self.equipment_params['k_factor'],
                                          self.SHIFT_NUMBER)
                ))
                index += 1
        # self.logger.debug("Output of equipment %s: %s" % (self.name, str(chart_data)))
        return dict(chart=chart_data)

    def get_additional_calculation(self, **kwargs):

        calculation = dict(
            sweep_time=kwargs['sweep_time']
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation).physical_value(
            'sweep_time').set_value_from_owner().set_unit(unit='s').append()

        return calculation_representation_builder.build()

    def get_indicators(self, **kwargs):

        calculation = dict(
            attenuator=kwargs['attenuator'],
            reference=float(kwargs['reference']) + self.equipment_params['k_factor'],
            sweep_time=kwargs['sweep_time'],
        )

        calculation_representation_builder = self.create_additional_calculation_builder(calculation) \
            .physical_value('attenuator').set_value_from_owner().append() \
            .physical_value('reference').set_value_from_owner().append() \
            .physical_value('sweep_time').set_value_from_owner().set_unit(unit='ms').append()

        return calculation_representation_builder.build()

    def map_start_status(self, **kwargs):
        base_kwargs = super().map_start_status(**kwargs)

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
            data=kwargs['chart'],
            labels=self.get_labels_for_chart()
        )

    def map_live_data(self, **kwargs):
        values = [float(d['y']) for d in kwargs['chart']]
        self.logger.debug('current values:'+str(values))

        return dict(
            **kwargs,
            min = min(values),
            max = max(values),
        )

    def generate_time_series(self, measure_id: int, begin, end, time_series_params) -> dict:
        """
        Generate a time_series chart for Narda
        :param measure_id:
        :param begin:
        :param end:
        :param time_series_params:
        :return: Bokeh Chart
        """

        # Imports
        import numpy as np
        import colorcet
        from bokeh.embed import json_item

        from bokeh.plotting import figure, ColumnDataSource
        from bokeh.models.ranges import Range1d
        from bokeh.models.mappers import LinearColorMapper

        from bokeh.models import (
            HoverTool,
            CustomJSHover,
            ColorBar,
            FuncTickFormatter,
            LinearAxis
        )

        from sqlalchemy import asc
        from fmeter.models import Measure

        # timeseries_params = request.get_json()
        # begin = datetime.strptime(timeseries_params['begin'], '%Y-%m-%d %H:%M:%S')
        # end = datetime.strptime(timeseries_params['end'], '%Y-%m-%d %H:%M:%S')
        # dataset_name = timeseries_params['keys']

        measure_entity = db_session.query(Measure).get(measure_id)  # type: Measure

        q = db_session.query(MeasureResult).join(MeasureRun).join(Measure).filter(*[
            MeasureRun.measure_id == measure_entity.id,
            MeasureRun.start_at >= begin,
            MeasureRun.start_at <= end
        ]).order_by(asc(MeasureResult.created_at))

        array = []
        y_labels = []
        for i in q.all():
            y_labels.append(datetime.fromtimestamp(i.data['time']).strftime('%Y-%m-%d %H:%M:%S'))
            array.append([int(b) for b in i.data['result'].split(",")])

        array.reverse()
        d = np.array(array)

        if time_series_params['autoscale']:
            FROM = min(map(min, array))
            TO = max(map(max, array))
        else:
            FROM = int(time_series_params['from'])
            TO = int(time_series_params['to'])

        p = figure(tools="pan,wheel_zoom,box_zoom,reset,crosshair,save")

        overrides = {}
        i = 0
        y_labels.reverse()
        for label in y_labels:
            overrides[i] = label
            i += 1

        p.yaxis.major_label_overrides = overrides
        p.sizing_mode = 'scale_width'

        # Zero padding
        p.x_range.range_padding = p.y_range.range_padding = 0

        y_to_datetime_mapping = CustomJSHover(code=f""" 
                    const datetimeLookup = {json.dumps(y_labels)};
                    return datetimeLookup[(special_vars.y | 0)];
            """)

        freq_formatter = CustomJSHover(code=""" 
                     function mapFnc( x,  in_min,  in_max,  out_min,  out_max){
                       return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
                     }

                     return `${Math.round(mapFnc(special_vars.x, 0, %d, %d, %d)).toLocaleString('hu-HU')} Hz`;
             """ % (max([len(l) for l in array]),
                    measure_entity.configuration['start_f'],
                    measure_entity.configuration['stop_f'])
                                       )

        color_bar = ColorBar(color_mapper=LinearColorMapper(
            low=FROM,
            high=TO,
            palette=colorcet.b_rainbow_bgyr_35_85_c73
        ), width=16, location=(0, 0))

        p.add_layout(color_bar, 'right')

        if measure_entity.equipment.slug == 'urh_band_measure_hp':
            source = ColumnDataSource(data=dict(
                image=[d],
                x=list(range(0, 6001))
            ))

            p.image(
                'image',
                source=source,
                x=0,
                y=0,
                dw=max([len(l) for l in array]),
                dh=len(array),
                color_mapper=LinearColorMapper(
                    low=FROM,
                    high=TO,
                    palette=colorcet.b_rainbow_bgyr_35_85_c73
                )
            )

            p.add_tools(HoverTool(
                tooltips=[
                    ("Frekvencia", "@x{custom}"),
                    ("Időbélyeg", "@image{custom}"),  # TODO nincs oka hogy image-t hasznaljuk
                    ("Jelszint", "@image dBuV")
                ],
                formatters=dict(
                    x=freq_formatter,
                    image=y_to_datetime_mapping
                )
            ))

        else:
            source = ColumnDataSource(data=dict(
                image=[d],
                x=list(range(0, 6001))
            ))

            p.image(
                'image',
                source=source,
                x=0,
                y=0,
                dw=6001,
                dh=len(array),
                color_mapper=LinearColorMapper(
                    low=FROM,
                    high=TO,
                    palette=colorcet.b_rainbow_bgyr_35_85_c73
                )
            )

            p.add_tools(HoverTool(
                tooltips=[
                    ("Frekvencia", "@x{custom}"),
                    ("Időbélyeg", "@image{custom}"),  # TODO nincs oka hogy image-t hasznaljuk
                    ("Jelszint", "@image dBuV/m")
                ],
                formatters=dict(
                    x=freq_formatter,
                    image=y_to_datetime_mapping
                )
            ))
        p.xaxis.visible = None

        p.extra_x_ranges = dict(
            hz_range=Range1d(measure_entity.configuration['start_f'], measure_entity.configuration['stop_f'])
        )

        p.add_layout(
            LinearAxis(
                axis_label="Frekvencia [ Hz ]",
                x_range_name='hz_range',
                formatter=FuncTickFormatter(code="return `${tick} Hz`")
            ),
            place='below'
        )

        p.toolbar.logo = None
        # output_file("image.html", title="wf")
        # show(p)  # open a browser
        return json_item(p)

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun,
                               antenna: Antenna):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure,
                                                    antenna=antenna)
        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)

        # Update sweep_time from last result and conversion to second
        # header_map['sweep_time']['value'] = measure_run.results.order_by(desc(MeasureResult.created_at)).first().data[
        #     'sweep_time']
        header_map['sweep_time']['value'] = 10
        self._header_map_scale_divide(header_map, 'sweep_time', 1000, 3)

        # Resolve antenna entity
        header_map['antenna']['value'] = antenna.name
        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [datetime.fromtimestamp(data['time']).strftime('%H:%M:%S'),
                data['result']]

    def map_markers(self, index, marker):
        return [
            str(index),  # Index
            str(self._convert_data(self.strip_unit(marker['title']) / 1000)),  # Frekvencia
            str(self._convert_data(self.strip_unit(marker['label']))),  # Tererosseg
            str(marker['text']),  # Comment
        ]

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
                                    k_factor=20.9,
                                    measure_result=measure_result,
                                    value=d) for d in data['result']])

        measure_result.results = jsonpickle.encode(data)

        db_session.add(measure_result)
        db_session.commit()

        return measure_result
