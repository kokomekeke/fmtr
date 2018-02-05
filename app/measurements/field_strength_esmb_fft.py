from app.measurements.base import *
import app
import eventlet
from statistics import median
from equipments.equipment_base import Equipment
from app.utils import hertz as format_hertz
from app import render_without_request
import pprint
import time



@kernel.service_decorator('field_strength_esmb_fft')
class MeasureFieldStrengthESMBFFT(Measure):
    print("esmb fft measure class")
    SHIFT_NUMBER = 120
    name = 'field_strength_esmb_fft'
    FREQ_FFT = 75000
    NO_VAL = 801
    esmb_measure = None
    print('begin the fft config in param')

    equipment_param_keys = ['frequency_f', 'avg_time_f', 'avg_mode_f', 'span_f', 'window_f', 'obw', 'start_f', 'stop_f', 'no_val_f']

    def config_equipment(self, config):
        print("configin eq in esmb_fft" + str(config))
        self.config = config
        print("configin eq in esmb_fft" + str(self.config))
        self.config['no_val_f'] = self.NO_VAL
        self.config['start_f'] = float(self.config['frequency_f']) - (int(self.config['span_f']) / 2)
        self.config['stop_f'] = float(self.config['frequency_f']) + (int(self.config['span_f']) / 2)
        self.equipment_params = {i: self.config[i] for i in self.equipment_param_keys}
        self.equipment_params['gpib_addr_f'] = self.equipment_db.ip_addr
        # self.equipment_params['port_f'] = self.equipment_db.port


        self.equipment_params['k_factor'] = self.config['antenna'].k_factor
        #self.equipment_params['k_factor'] = 20.9
        self.equipment_params['freq_fft_f'] = self.FREQ_FFT

        print('during the esmb_fft conf')
        super().config_equipment(self.equipment_params)
        print('finished the esmb_fft conf')

    def optimize_data_for_chart(self, row):
        print("optimizng data for charts in esmb fft")
        data = row
        data_len = len(data)
        self.calculate_chunk_len(data_len)


        esmb_id=((self.config['esmb_id']))
        # TODO emsb frekijét ki kell venni a db-ből
        self.esmb_conf=(self.get_esmb_config(esmb_id))


        esmb_conf_n=self.esmb_conf.replace('null', 'None')
        esmb_conf_f = esmb_conf_n.replace('false', 'False')
        string = (esmb_conf_f.replace('true', 'True'))


        #print('esmb freki elott'+str(string))


        #string={"interval": 100, "k_factor": 10.0, "antenna": {"_sa_instance_state": {"py/object": "sqlalchemy.orm.state.InstanceState", "py/state": {"parents": {}, "_pending_mutations": {}, "class_": {"py/type": "app.models.Antenna"}, "expired_attributes": {"py/set": []}, "load_path": [{"py/tuple": [{"py/type": "app.models.Workstation"}, "equipments"]}, {"py/tuple": [{"py/type": "app.models.Equipment"}, "antennas"]}, {"py/tuple": [{"py/type": "app.models.Antenna"}, None]}], "key": {"py/tuple": [{"py/type": "app.models.Antenna"}, {"py/tuple": [1]}]}, "load_options": {"py/set": []}, "instance": {"py/id": 0}, "manager": {"class_": {"py/type": "app.models.Antenna"}, "py/object": "sqlalchemy.orm.instrumentation._SerializeManager"}, "expired": False, "committed_state": {"id": {"py/reduce": [{"py/type": "sqlalchemy.util.langhelpers.symbol"}, {"py/tuple": ["NEVER_SET", "x", -1197725354863385683]}, None, None, None]}, "workstation_id": {"py/id": 3}, "name": {"py/id": 3}, "k_factor": {"py/reduce": [{"py/type": "sqlalchemy.util.langhelpers.symbol"}, {"py/tuple": ["NO_VALUE", "x", -4932973154988999995]}, None, None, None]}}, "modified": True}}, "py/object": "app.models.Antenna", "k_factor": 10.0, "id": 1, "workstation_id": 1, "name": "RohdeSchwarz"}, "det_f": "PEAK", "bw_f": 9000, "divider_f": "NORMAL", "frequency_f": 540000, "ip_addr_f": "10.0.2.10", "auto_export": False, "dem_f": "AM", "meas_time_f": 200, "period": 10, "port_f": "5555"}


        #occur problem when unparsing json thus make a solution instead of json
        string=str(string)
        freq = string.split("frequency_f")
        print('frequ string: ', freq[1])

        seek_freq = freq[1].split(',')
        without_comma = (seek_freq[0]).split(':')
        norm_form = str(without_comma[1])
        ##end of the calculation result is norm_form in Hz



        #print('konfig'+str(self.config))


        #esmb_freq=float(self.config['frequency_f'])
        print('esmb freki: ' + str(norm_form))
        self.esmb_freq=int(str(norm_form.strip()))
        #self.esmb_freq = int(string)

        #start = float(self.config['start_f']) /the ffts start
        start=float(self.esmb_freq)-(float(self.config['span_f'])/2)
        step = float(float(self.config['span_f']) / data_len)

        # TODO hogyan számoljuk ki a frekvenciatartományt?

        chart_data = []
        index = 0
        if data_len < self.data_target_len * 2:
            for v in data:
                print('esmb fft ant fact norm proc' + str(self.config['antenna'].k_factor)+','+str(self.esmb_measure.amp_k_fact)+','+str(self.SHIFT_NUMBER))
                chart_data.append(dict(
                    x=(start + (step*index)),
                    y=self.do_calculation(v, self.config['antenna'].k_factor + self.esmb_measure.amp_k_fact, self.SHIFT_NUMBER)
                    #y=self.do_calculation(v, 20.9 + self.esmb_measure.amp_k_fact,self.SHIFT_NUMBER)

                ))
                index += 1
        else:
            for chunk in self.chunks(data, self.config['data_chunks_len']):
                # print(start, step, index, self.config['data_chunks_len'])
                print('esmb fft ant fact'+str(self.config['antenna'].k_factor))
                chart_data.append(dict(
                    x=(start + (step*index*self.config['data_chunks_len'])),
                    y=self.do_calculation(max([float(i) for i in chunk]), self.config['antenna'].k_factor + self.esmb_measure.amp_k_fact, self.SHIFT_NUMBER)
                    #y=self.do_calculation(max([float(i) for i in chunk]),  20.9 + self.esmb_measure.amp_k_fact,self.SHIFT_NUMBER)

                ))
                index += 1

        return chart_data

    @staticmethod
    def get_additional_calculation(data):
        print("getting adttiinonal data for calculation in esmb fft")
        values = [d['y'] for d in data['results']]

        min_value = min(values)
        max_value = max(values)

        calculation = {
            'min': "%.2f dBuV/m" % min_value,
            'max': "%.2f dBuV/m" % max_value,
            'median': "%.2f dBuV/m" % median(values),
            'range': "%.2f dBuV/m" % (max_value - min_value),
            'obw_left': format_hertz(data['obw_data']['left_freq']),
            'obw_right': format_hertz(data['obw_data']['right_freq']),
            'obw': format_hertz(data['obw_data']['band']),
            'seek_freq': format_hertz(data['seek_level']['seek_freq']),
            'seek_level': "%.2f dBuV/m" % data['seek_level']['seek_level'],
            'amp_k_fact': data['amp_k_fact']
        }

        return calculation

    def run(self):
        print("esmb fft running in emasure class")
        # TODO hogyan számoljuk ki a várható min maxot
        self.esmb_measure = app.kernel().service('field_strength_esmb')
        result_max = self.SHIFT_NUMBER + float(self.config['antenna'].k_factor) + self.esmb_measure.amp_k_fact
        #result_max = self.SHIFT_NUMBER + float(20.9 + self.esmb_measure.amp_k_fact)

        edges = {'max': result_max, 'min': 0}

        socket = app.kernel().socketio
        socket.emit('m_' + self.name + '_status', dict(
            status='start',
            max=edges['max'],
            min=edges['min'],
            #config=render_without_request('measurements/'+self.measure.equipment.slug+'/config_form_together.html', fft_measure=self.measure, esmb_measure=self.esmb_measure.measure)
            #TODO it is wrong
        ))

        equipment = self.get_equipment()  # type: Equipment
        print('field equipments:' + str(equipment))

        try:
            for row in equipment.measure(self.equipment_params, self.esmb_measure):


                print(row['obw_data']['right_freq'])
                chart_data = self.optimize_data_for_chart(row['result'])
                print('optimized chart data'+str(row['result']))
                row['highest']['seek_level'] = round(row['highest']['seek_level'], 2)
                row['highest']['seek_freq'] = round(row['highest']['seek_freq'], 2)-((self.config['frequency_f'])-float(self.esmb_freq))
                row['obw_data']['right_freq'] = round(row['obw_data']['right_freq'], 2) - ((self.config['frequency_f']) - float(self.esmb_freq))
                row['obw_data']['left_freq'] = round(row['obw_data']['left_freq'], 2) - ((self.config['frequency_f']) - float(self.esmb_freq))
                chart_data = dict(
                    seek_level=row['highest'],
                    obw_data=row['obw_data'],
                    data=chart_data,
                    labels=self.get_labels_for_chart(),
                    max=edges['max'],
                    min=edges['min'],
                    additional_calculation=LabelMap.get_label_value_map('additional_calculations', self.get_additional_calculation({
                        'results': chart_data,
                        'obw_data': row['obw_data'],
                        'seek_level': row['highest'],
                        'amp_k_fact': self.esmb_measure.amp_k_fact
                    }))
                )
                self.save_result(row, chart_data)
                socket.emit('m_' + self.name, chart_data)
                eventlet.sleep(0.001)
        except MeasureException as e:
            socket.emit('m_' + self.name + '_status', dict(status='error', errors={'global': e.args[0]}))

        socket.emit('m_' + self.name + '_status', dict(status='stop'))
