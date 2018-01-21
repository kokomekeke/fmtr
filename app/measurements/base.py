import app
import subprocess
from app.exceptions import *
from datetime import datetime
import importlib
from app.exporters.base_measurement import BaseMeasurementExport
from equipments.equipment_base import Equipment
from app.models import db_session, MeasureResult, MeasureRun, Measure as MeasureModel, Equipment as EquipmentModel, Global, Schedule
import jsonpickle
import threading
from math import ceil, floor
from sqlalchemy import inspect
from app.label_map import LabelMap
import logging
import time
import calendar


kernel = app.kernel()


class Measure:
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("measure class")
    labels_for_chart = None
    equipment = None
    equipment_db = None
    name = None
    measure = None
    measure_run = None
    measure_schedule=None
    measure_results=None
    # script_config = 'config.py'  # TODO elvileg már nem kell
    # script_measure = 'measure.py'  # TODO elvileg már nem kell
    config = None
    equipment_params = None
    equipment_params_json = None
    SHIFT_NUMBER = 107.0
    data_target_len = 500
    is_working = False

    def __init__(self):
        print("initing measure class with",self)
        for x in kernel.workstation.equipments:
            if x.slug == self.name:
                self.equipment_db = x
                break
        # self.equipment_db = kernel.workstation.equipments.filter(EquipmentModel.slug==self.name).first()

    def set_measure(self, measure: MeasureModel):
        print("setting measure in emasure calss")
        self.measure = measure

        print('ez az id'+str(self.measure.id))


        #sch = Schedule.query.get(self.measure.id)
        #print("ez az indulas"+str(sch.start_date))




    def get_equipment(self):
        print("getting equipment in measure class")
        if self.equipment is None:
            importlib.import_module('equipments.'+kernel.environment+'.'+self.name)
            self.equipment = kernel.service(self.name + '_eq')  # type: Equipment
        return self.equipment

    def get_is_working(self):

        return self.is_working

    def set_working(self, status):


        logging.getLogger('app').warning("now setting work status of: %s to :%s",self.name,status)
        # print("set working start")
        self.is_working = self.equipment_db.is_working = status
        # print("set working 1")
        self.equipment_db = db_session.merge(self.equipment_db)
        # print("set working 2")
        db_session.commit()
        # print("set working 3")

    def config_equipment(self, parameters):
        print("configigin egqipment in measure class")
        if self.get_is_working():
            raise MeasureException('Equipment is busy.')
        self.set_working(True)
        # print("config eq")
        self.labels_for_chart = None
        self.update_measure_config(self.equipment_params)
        self.save_measure_run()
        equipment = self.get_equipment()  # type: Equipment
        equipment.config(parameters)
        self.set_working(False)



    def get_schedule(self):

        print('id sch'+str(self.measure.id))
        #sch = Schedule.query.get((self.measure.id))
        #start=str(sch.start_date)

        measure_keys = db_session.query(Schedule).filter_by(measure_id=self.measure.id).all()

        i=0

        time_norm = "2018-01-19 12:57:00"

        while(1):
            try:
                act = time.time()

                print('act time:' + str(act))
                print('meresi id' + str(measure_keys[i].id))

                print('meresi start' + str(measure_keys[i].start_date))

                start_time = str(measure_keys[i].start_date)
                start = calendar.timegm(time.strptime(start_time, '%Y-%m-%d  %H:%M:%S'))
                start_relative = float(str(start))
                print('relative start:'+str(start_relative))
                diff_time=act-start_relative
                if i==0:
                    sch_diff=diff_time
                    start_sch=start_relative
                    time_norm = str(measure_keys[i].start_date)

                if diff_time<=sch_diff and diff_time>=0:
                    sch_diff=diff_time
                    start_sch=start_relative
                    time_norm = str(measure_keys[i].start_date)

                #print('measure sch id:' + str(self.measure_schedule.id))
                print('sch difference' + str(diff_time))
                print('sch difference'+str(sch_diff))
                print('sch start' + str(start_relative))
                print('sch start norm' + str(time_norm))

            except(IndexError):
                print('get out')
                break
            i=i+1

        print('final sch start' + str(start_relative))
        print('final sch start norm' + str(time_norm))

        print('return with sch start')

        start_sch=str(start_sch)
        sch_split = start_sch.split('.')
        first_sch = sch_split[0]
        print('scheduler beginning'+str(first_sch))


        #time_sch = time_norm
        time_sch=start_relative


        print('act_time:' + str(time_sch))

        return time_sch

    def get_sch_type(self):
        print('id sch' + str(self.measure.id))
        # sch = Schedule.query.get((self.measure.id))
        # start=str(sch.start_date)

        measure_keys = db_session.query(Schedule).filter_by(measure_id=self.measure.id).all()

        i = 0
        while (1):
            try:
                act = time.time()

                print('act time:' + str(act))
                print('meresi id' + str(measure_keys[i].id))

                print('meresi start' + str(measure_keys[i].start_date))

                start_time = str(measure_keys[i].start_date)
                start = calendar.timegm(time.strptime(start_time, '%Y-%m-%d  %H:%M:%S'))
                start_relative = float(str(start))
                print('relative start:' + str(start_relative))
                diff_time = act - start_relative
                if i == 0:
                    sch_diff = diff_time
                    start_sch = start_relative
                    time_norm = start_time
                    run_type=str(measure_keys[i].run_type)

                if diff_time <= sch_diff and diff_time >= 0:
                    sch_diff = diff_time
                    time_norm = start_time
                    run_type=str(measure_keys[i].run_type)

                # print('measure sch id:' + str(self.measure_schedule.id))
                print('sch difference' + str(diff_time))
                print('sch difference' + str(sch_diff))
                print('sch start' + str(start_relative))
                print('sch start norm' + str(time_norm))

            except(IndexError):
                print('get out')
                break
            i = i + 1

        print('final sch start' + str(start_relative))
        print('final sch start norm' + str(time_norm))
        print('type:'+str(run_type))

        print('return with sch type')


        return run_type

    def get_esmb_config(self, esmb_id):
        self.esmb_id=esmb_id
        conf_row = MeasureModel.query.get((self.esmb_id))
        conf_res = (conf_row.config)

        return conf_res

    def get_ek_config(self, ek_id):
        self.ek_id=ek_id
        conf_row = MeasureModel.query.get((self.ek_id))
        conf_res = (conf_row.config)

        return conf_res



    def get_label_value_map(self):
        print("getting label value map,in measure class")
        return LabelMap.get_label_value_map(self.equipment_db.slug, jsonpickle.decode(self.measure.config))

    def calculate_chunk_len(self, data_len):
        print("calculating chunk length in measure class")
        if 'step' not in self.config or 'data_chunks_len' not in self.config:
            self.config['step'] = round(
                (float(self.config['stop_f']) - float(self.config['start_f'])) / data_len, 4)

            if data_len < self.data_target_len * 2:
                self.config['data_chunks_len'] = 1
            else:
                self.config['data_chunks_len'] = ceil(data_len / self.data_target_len)

    def get_labels_for_chart(self):
        print("getting labels fro charts in emasure class")
        if self.labels_for_chart is None:
            data_len = self.config['no_val_f']
            if data_len < self.data_target_len * 2:
                # kevés adatnál, nincs chunk
                self.labels_for_chart = [int(self.config['start_f']) + (x * self.config['step'] * self.config['data_chunks_len'])
                        for x in range(data_len)]
            else:
                # sok adatnál, chunk
                self.labels_for_chart = [int(self.config['start_f']) + (x * self.config['step'] * self.config['data_chunks_len'])
                        for x in range(0, int(ceil(data_len / self.config['data_chunks_len'])))]

        return self.labels_for_chart

    def chunks(self, l, n):
        print("yiealding chunks")
        """Yield successive n-sized chunks from l."""
        for i in range(0, len(l), n):
            yield l[i:i + n]

    @staticmethod
    def get_additional_calculation(data):
        print("get additional calulation in measure class with data :",data)
        raise NotImplemented('This method must be implemented!')

    @staticmethod
    def do_calculation(value, k_factor, shift_number):
       #print("doing calucations in emasure class")
        return round(shift_number + float(k_factor) + float(value), 2)

    def save_result(self, data, chart_data):
        print("saving result in measure class")
        
        mr = MeasureResult()
        mr.created_at = datetime.now()
        mr.results = jsonpickle.encode(data)
        mr.chart_data = jsonpickle.encode(chart_data)
        mr.measure_run_id = self.measure_run.id
        print('measure run id:'+str(mr.measure_run_id))
        db_session.add(mr)
        # m2.measure_results.append(mr)
        db_session.commit()
        # db_session.flush()

    def save_globals(self, globals):
        print("saving global in measure class")

        gl = Global.query.get(1)
        #gl=Global()
        #gl.name=self.measure_run.id



        korr= jsonpickle.encode(globals)
        korrection=korr.split(" ")
        korrection=korrection[1]
        korrection=float(korrection.replace("}",""))
        #gl.id=1
        #korrection=112
        #gl.name="frekvencia korrekció [Hz]"
        gl.k_factor=float(korrection)
        #gl.date=str(datetime.now())


        print('succes db modify'+str(korrection))
        #db_session.add(gl)
        db_session.commit()
        gl = Global.query.get(1)
        seged=str(gl.k_factor)
        print('ez a db-be elmentett'+seged)
        db_session.close()




    def save_measure_run(self):
        print("saving the measure run to the database in measure class")
        run = MeasureRun()
        run.start_at = datetime.now()
        run.measure_id = self.measure.id

        db_session.add(run)
        db_session.commit()

        self.measure_run = run

    def update_measure_config(self, config):
        print("updating measure config in measure class with ",config)
        measure_config = jsonpickle.decode(self.measure.config)

        for key in config:
            measure_config[key] = config[key]

        self.measure.config = jsonpickle.encode(measure_config)

        db_session.merge(self.measure)
        db_session.commit()

    def do_measure(self):
        print("doing emasure in measure class")
        # print("do meas inside pre")
        if self.get_is_working():
            # print("is working excp")
            raise MeasureException('Equipment is busy.')

        # print('set working', self.name)
        self.set_working(True)
        # print("do meas inside ppost")
        self.run()

        self.export()
        self.measure = None
        self.set_working(False)

    def export(self,to_zip=True):
        print("exportin in measure class")
        if 'auto_export' not in self.config:
            self.config['auto_export'] = False
            print("now in export base.py")
        if self.config['auto_export']:

            print('available export')
            export = BaseMeasurementExport(self.measure_run)
            export.export_in_thread(None,to_zip)


    def run(self):
        pass
