from app.measurements.base import *
import app
import eventlet
from math import ceil

from app.models import Antenna
from equipments.equipment_base import Equipment
from app import render_without_request


@kernel.service_decorator('occupancy_hp')
class MeasureServiceOccupancyHP(MeasureService):
    name = 'occupancy_hp'
    print("occupancy hp measure")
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
        'sweep_time'
    ]

    equipment_sch = [
        'start_time_sch',
        'sch_type'
    ]

    export_type = 'BANDSCAN'
    export_header_labelmap = 'hp_export'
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

    def __init__(self):
        super().__init__(frontend_enabled=False)

    def config_equipment(self, config):
        print("configing eq in occupancy hp:" + str(config))
        self.config = config
        self.equipment_params = {i: config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        self.equipment_params['k_factor'] = db_session.query(Antenna).get(self.config['antenna']).k_factor
        self.config['step'] = round(
            (int(self.config['stop_f']) - int(self.config['start_f'])) / int(self.config['no_val_f']), 2)
        '''
        #self.equipment_params['start_time_sch']=str(time.time())
        self.equipment_params['start_time_sch'] = str(self.get_schedule()) #TODO 2 nd case parameter not accepted
        self.equipment_params['sch_type'] = str(self.get_sch_type()) #TODO 2nd case parameter not accepted
        print('asserted:' + str(self.equipment_params['start_time_sch']))
        print('asserted type:' + str(self.equipment_params['sch_type']))

        print('hp params:'+str(self.equipment_params))
        '''

        if int(self.config['no_val_f']) < self.data_target_len * 2:
            self.config['data_chunks_len'] = 1
        else:
            self.config['data_chunks_len'] = ceil(int(self.config['no_val_f']) / self.data_target_len)

        super().config_equipment(self.equipment_params)

    def give_schedule(self, sch):
        print("configing sch in hp")
        self.sch = sch
        self.equipment_sch['start_time_sch'] = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
        self.equipment_sch['sch_type'] = str(self.get_sch_type())  # TODO 2nd case parameter not accepted

        print('asserted:' + str(self.equipment_sch['start_time_sch']))
        print('asserted type:' + str(self.equipment_sch['sch_type']))

        print('hp eq sch:' + str(self.equipment_sch))

        super().give_schedule(self.equipment_sch)

    def optimize_data_for_chart(self, row):
        print("optimizng data for charts in occupancy hp")
        # row = row.strip("\r\n\t")
        # data = row.split(',')
        data = row
        self.config['no_val_f'] = data_len = int(len(data))
        self.calculate_chunk_len(data_len)

        start = int(self.config['start_f'])
        step = int(self.config['step'])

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

        return chart_data

    def run(self):
        print("occupancy hp measure run")
        result_max = int(self.config['ref_level_f']) + self.SHIFT_NUMBER + float(self.equipment_params['k_factor'])
        edges = {'max': result_max, 'min': result_max - 120}

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=edges['max'],
            min=edges['min'],

            config=render_without_request(
                'measurements/' + self.name + '/config_form_static.html',
                measure_config=self.get_label_value_map())
        ))

        equipment = self.get_equipment()  # type: Equipment

        self.sch_start = str(self.get_schedule())  # TODO 2 nd case parameter not accepted
        self.sch_type = str(self.get_sch_type())  # TODO 2nd case parameter not accepted

        equipment.measure(self.equipment_params)

        try:
            for row in equipment.measure(self.equipment_params):
                chart_data = self.optimize_data_for_chart(row['result'])
                print('sweep' + str(row['sweep_time']))
                self.config['sweep_time'] = (row['sweep_time'])
                print('sweep after req' + str(self.config['sweep_time']))
                chart_data = dict(
                    data=chart_data,
                    labels=self.get_labels_for_chart(),
                    max=edges['max'],
                    min=edges['min'],
                    sweep_time=row['sweep_time'])
                '''
                chart_data = dict(
                    data=chart_data,
                    labels=self.get_labels_for_chart(),
                    sweep_time=row['sweep_time'],

                    max=edges['max'],
                    min=edges['min']
                )
                self.save_result(row, chart_data)
                '''
                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))

    def generate_export_header(self, workstation: Workstation, measure: MeasureModel, measure_run: MeasureRun):
        header_map = super().generate_export_header(workstation=workstation, measure_run=measure_run, measure=measure)

        # Start frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'start_f', 1000)
        # Stop frequency conversion to kHz
        self._header_map_scale_divide(header_map, 'stop_f', 1000)
        # Scan time conversion to second
        self._header_map_scale_divide(header_map, 'sweep_time', 1000)
        # Resolve antenna entity
        header_map['antenna']['value'] = db_session.query(Antenna).get(header_map['antenna']['value']).name

        return header_map

    def generate_export_item(self, measure_result: MeasureResult, k_factor):
        data = measure_result.data
        return [self._convert_timestamp(data['time'])] + [self._calculate_actual_value(
            measure_result=measure_result,
            k_factor=k_factor,
            value=d) for d in data['result']]
