print('IMPORT APP.EXPORTERS.BASE_MEASUREMENT')
import glob
import os.path
import threading
import zipfile
from datetime import datetime
from mimetypes import MimeTypes

import jsonpickle
from flask import send_file, current_app

import app
from app.label_map import LabelMap
from app.measurements import base as measurements_base
from app.models import MeasureResult
from app.models import MeasureRun, Measure, db_session

kernel = app.kernel()

class BaseMeasurementExport:
    EXPORT_FOLDER = 'exports'

    def __init__(self, measure_run_id, from_time=None, to_time=None):
        current_app.logger.info('Start exporter from measure run[%s]' % measure_run_id)
        self.measure_run = db_session.query(MeasureRun).get(measure_run_id)
        self.from_time = from_time
        self.to_time = to_time
        self.file = None

    def multi_replacer(self, replaceable_string, replacer_list=("[", "]", " "), replaceable=""):
        for replacement in replacer_list:
            replaceable_string = replaceable_string.replace(replacement, replaceable)
        return replaceable_string

    def export(self, ids_to_include=None, to_zip=True):

        file_name = self._generate_file_name()
        export_path = self._get_export_path()
        self._open_file(export_path, file_name)

        meta = self._get_meta()

        results = self.get_results(ids_to_include)

        #print('result send for processing' + str(results))

        for value in meta:
            self.file.write("%s: %s\n" % (value[0], value[1]))

            #print('load into file'+str(value))
        self.file.write("\n")


        for result in results:
            if "gps_request" != self.measure_run.measure.equipment.slug:
                result[1] = result[1].split(",")
                #print('result of the chart' + str(result[1]))
                self.file.write("%s,%s\n" % (
                    result[0], self.multi_replacer(str([int(float(separate_value)) for separate_value in result[1]]))))
            else:
                # result[1] = result[1].split(",")
                # result[2] = result[2].split(",")
                #print('result of the second' + str(result[2]))
                self.file.write("%s,%s,%s\n" % (str(result[0]), str(result[1]), str(result[2])))

        self._close_file()
        if to_zip:
            zip_file_name = file_name.replace(".csv", ".zip")
            zip_file_name = os.path.join(export_path, zip_file_name)
            #print(zip_file_name)
            #print(export_path)
            zip_name = zipfile.ZipFile(zip_file_name, "w", zipfile.ZIP_DEFLATED)

            zip_name.write(os.path.join(export_path, file_name), file_name)
            #print("zipped the file to " + str(zip_file_name))

    def export_in_thread(self, ids_to_include=None, to_zip=True):
        #print("now exporting in thread")
        thread = threading.Thread(target=self.export, args=[ids_to_include, to_zip])
        thread.daemon = True
        thread.run()
        #print("sterted Thread")

    def alter_meta(self, meta):
        # TODO, #219: Ezt egy dal metódus hívással kell megtenni. A külön szál miatt a db_session lezáródik.
        meas = db_session.query(Measure).get(self.measure_run.measure_id)
        if meas.equipment.slug == 'narda' or meas.equipment.slug == "occupancy_hp":
            map = LabelMap.get_label_value_map('narda_export',
                                               jsonpickle.decode(self.measure_run.measure.config))
            actual_id = (((self.measure_run.id)))
            #print('ac id' + str(actual_id))

            measure_results_data = MeasureResult.query.get(actual_id).measure_run_id
            # measure_results_data = self.measure_run.results #we need choose a to connect to db
            #print('db data' + str(measure_results_data))

            measure_run = MeasureRun.query.get(actual_id)
            measure_keys = db_session.query(MeasureResult).filter_by(measure_run_id=actual_id).first()

            last_res = (jsonpickle.decode(measure_keys.results))
            #print('meresi id' + str(measure_keys.id))

            swe = LabelMap.get_label_value_map('narda_export',
                                               jsonpickle.decode(measure_keys.results))
            #print('sweep map' + str(swe))

            # print('result from'+str((self.measure_results.created_at)))

            label_values = {
                'start_f': 'FreqStart',
                'stop_f': 'FreqStop',
                'rbw_f': 'FilterBandwith',
                'antenna': 'Antenna type',
                'no_val_f': 'DataPoints',
                'period': 'Sampling period',
                'det_f': 'Detector',
                'sweep_time': 'ScanTime',
                # 'period': 'ScanTime',

            }
            static_data = {
                'Date': (self.measure_run.start_at.strftime("%Y-%m-%d")),
                'LevelUnits': "dBuV/m",
            }
            '''
            sweep_time=OccupancyHPForm.sweep_time
            print('requested_swe'+str(sweep_time))
            '''
            # print("altering metadata")
            # print(map.values(),"VALUES OF MAP")
            # print(map.keys(),"KEYS OF MAP")
            # print(type(meta))
            temp_dict = {}
            temp_sweep = {}

            #print('map' + str(map))
            # print(label_values.values(),"SELECTED LABELS")
            for labels in label_values.keys():
                for label_value in map.keys():
                    if label_value == labels:
                        #print(map[labels])
                        #print('matrica' + str(label_value))
                        if label_value == 'sweep_time':
                            temp_dict[labels] = swe[labels]
                        else:

                            temp_dict[labels] = map[labels]

            for labels in label_values.keys():
                for label_value in swe.keys():
                    if label_value == labels:
                        # print(map[labels])
                        temp_sweep[labels] = swe[labels]
                        # print(temp_dict,"TEMPORARY")

            #print('sweep temp' + str(temp_sweep))

            #print('included' + str(temp_dict.values()))
            #print('label values' + str(len(temp_dict.values())))

            for i in range(0, len(temp_dict.values())):
                for label_value in temp_dict.values():
                    #print('label_value1')
                    sweep_value = temp_sweep.values()

                    #print(label_value)

                    if (label_value['label'] == 'FreqStart' and i == 0):
                        #print('label_value9' + ',' + str(i))
                        meta.append((label_value['label'], str(int(label_value['value'] / 1000))))
                    elif (label_value['label'] == 'FreqStop' and i == 1):
                        #print('label_value10' + ',' + str(i))
                        meta.append((label_value['label'], str(int(label_value['value'] / 1000))))

                    elif (label_value['label'] == 'Detector' and i == 6):
                        #print('label_value11' + ',' + str(i))
                        meta.append((label_value['label'], str((label_value['value']))))

                    elif (label_value['label'] == 'DataPoints' and i == 4):
                        #print('label_value12' + ',' + str(i))
                        meta.append((label_value['label'], str(int(label_value['value']))))

                    elif (label_value['label'] == 'ScanTime' and i == 5):
                        #print('label_value13' + ',' + str(i))
                        meta.append(("ScanTime", str(label_value['value'])))


                    elif (label_value['label'] == "RBW" and i == 3):
                        #print('label_value3' + str(i))
                        rbw_level = str(label_value['value'])
                        meta.append(("FilterBandwith", rbw_level))
                        # needed to be able to pass static data in the rigth order
                        meta.append(('LevelUnits', "dbuV/m"))
                        meta.append(('Date', (self.measure_run.start_at.strftime("%Y-%m-%d"))))

                    elif (label_value['label'] == 'Antenna type' and i == 2):
                        #print('label_value4' + str(i))

                        # rbw_level = str(label_value['RBW'])
                        meta.append((label_value['label'], str(label_value['value'])))

                    else:
                        print('NOP') 
                        #print('label_value6' + str(i))
                        # meta.append((label_value['label'], str(label_value['value'])))

            #print(meta, "META FINAL")
            #print("altering meta")
            # make into sequence the meta data

            return meta
        else:
            # TODO, #219: Ezt egy dal metódus hívással kell megtenni. A külön szál miatt a db_session lezáródik.
            meas = db_session.query(Measure).get(self.measure_run.measure_id)
            map = LabelMap.get_label_value_map(meas.equipment.slug,
                                               jsonpickle.decode(meas.config))
            #print("altering metadata")

            return meta + [(label_value['label'], label_value['value']) for label_value in map.values()]

    def get_results(self, ids_to_include):
        results = []
        # TODO, #219: Ezt egy dal metódus hívással kell megtenni. A külön szál miatt a db_session lezáródik.
        meas = db_session.query(Measure).get(self.measure_run.measure_id)
        measure_config = jsonpickle.decode(meas.config)

        if self.from_time and self.to_time:
            measure_run_results = self.measure_run.results.filter(
                MeasureResult.created_at > self.from_time,
                MeasureResult.created_at < self.to_time)
        else:
            measure_run_results = self.measure_run.results

        for measure_result in measure_run_results:
            if ids_to_include is None or measure_result.id in ids_to_include:

                kernel.app.logger.warning('Export measurement %s ...' % self.measure_run.measure.equipment.slug)
                kernel.app.logger.info('Configuration: %s ...' % measure_config)

                result = jsonpickle.decode(measure_result.results)
                kernel.app.logger.info('results to zip gps results' + str(result))

                if "gps_request" == self.measure_run.measure.equipment.slug:
                    result['result_n'] = [result['result_n']]
                    result['result_e'] = [result['result_e']]
                elif type(result['result']) is str:
                    result['result'] = [result['result']]
                    # result['amp_k_fact']=[result['amp_k_fact']]


                if ("field_strength_esmb_fft"==self.measure_run.measure.equipment.slug or "esmb_fft_frequency_corr"==self.measure_run.measure.equipment.slug):
                    #print('atttenuation from esmb'+str(result['amp_k_fact']))
                    #print('actual k fact'+str(measure_config['k_factor']))
                    #print('data result esmb_fft:' + str(result))
                    raw_values = [
                        str(self.calculate_result(raw_result,
                                                  measure_config['k_factor']) + result['amp_k_fact'] + 13)
                        # TODO 13 complement 107 thus shift number 120
                        for raw_result in result['result']
                    ]
                    #print('result after calculation:'+str(raw_values))

                elif ("field_strength_esmb" == self.measure_run.measure.equipment.slug or
                      "field_strength_ek" == self.measure_run.measure.equipment.slug
                ):
                    raw_values = [
                        str(self.calculate_result(raw_result,
                                                  measure_config['k_factor']) - (
                                measurements_base.Measure.SHIFT_NUMBER))
                        # TODO 13 complement 107 thus shift number 120
                        for raw_result in result['result']
                    ]
                elif ("frequency_ek_fft" == self.measure_run.measure.equipment.slug or
                      "fft_frequency_corr" == self.measure_run.measure.equipment.slug):

                    #print('actual k fact'+str(measure_config['k_factor']))
                    #print('data result fft:' + str(result))
                    raw_values = [
                        str(self.calculate_result(raw_result,
                                                  measure_config['k_factor']) + 13)
                        # TODO 13 complement 107 thus shift number 120
                        for raw_result in result['result']
                    ]
                    #print('result after calculation:'+str(raw_values))
                elif "gps_request" != self.measure_run.measure.equipment.slug:
                    raw_values = [
                        str(self.calculate_result(raw_result,
                                                  measure_config['k_factor']))
                        for raw_result in result['result']
                    ]

                else:
                    raw_values = [
                        str(raw_result)

                        for raw_result in result['result_e']
                    ]

                    raw_values_2 = [
                        str(raw_result_2)

                        for raw_result_2 in result['result_n']
                    ]
                    #print('gps save e' + str(raw_values))
                    #print('gps save n' + str(raw_values_2))

                if "gps_request" != self.measure_run.measure.equipment.slug:
                    results.append([
                        datetime.fromtimestamp(result['time']).strftime('%H:%M:%S'),
                        ", ".join(raw_values)
                    ])
                elif "gps_request" == self.measure_run.measure.equipment.slug:

                    # result_save=[datetime.fromtimestamp(result['time']).strftime('%H:%M:%S'), raw_values]
                    # results.append((result_save.join(",")))
                    #print('save vals' + str((raw_values)))
                    results.append([
                        datetime.fromtimestamp(result['time']).strftime('%H:%M:%S'),
                        ",".join(raw_values), ",".join(raw_values_2)

                    ]
                        # join the other

                    )
                    '''
                    results.append([
                        datetime.fromtimestamp(result['time']).strftime('%H:%M:%S'),
                        ",".join(raw_values_2)
                    ]
                    )
                    '''
                    #print('results to save: ' + str(results))




                else:
                    results.append(raw_values)

        #print('res send back' + str(results))
        return results

    def calculate_result(self, raw_result, k_factor):
        """
            you may want to override this function to
            do all the necessary calculations on the raw data
            before writing it into the export
        """

        #print('act measure shift number:'+str(measurements_base.Measure))

        return measurements_base.Measure.do_calculation(raw_result, k_factor, measurements_base.Measure.SHIFT_NUMBER)

    def download_response(self):
        #print("downloading normal")
        file_name = self.file.name
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def download_response_zipped(self):
        #print("downloading Zip")
        file_name = (self.file.name).replace(".csv", ".zip")
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def get_exports_list(self):
        exports = []
        export_path = self._get_export_path()
        file_pattern = os.path.join(export_path, '*.csv')

        if not os.path.exists(export_path):
            return exports

        files = glob.glob(file_pattern)
        for file_path in files:
            exports.append({
                'path': file_path,
                'name': os.path.basename(file_path),
                'stat': os.stat(file_path),
                'mime': MimeTypes().guess_type(file_path)[0]
            })

        exports.sort(key=lambda export: export['stat'].st_ctime, reverse=True)

        return exports

    def _get_export_path(self):
        return os.path.join(self.EXPORT_FOLDER, str(self.measure_run.id))

    def _generate_file_name(self):
        return "%s.csv" % datetime.now().strftime('%Y_%m_%d_%H_%M_%S')

    def _open_file(self, path, name, mode='w'):
        os.makedirs(path, exist_ok=True)
        self.file = open(os.path.join(path, name), mode, encoding='utf-8')

    def _close_file(self):
        self.file.close()

    def floating_converter(self, floating_number):
        coordinates = []
        coordinates.append(int(floating_number))
        for i in range(2):
            floating_number = floating_number - int(floating_number)
            floating_number *= 100
            coordinates.append(int(floating_number))
        return coordinates

    def _get_meta(self):
        meas = db_session.query(Measure).get(self.measure_run.measure_id)
        #print('meta sum get')
        #print('act exp slug' + str(meas.equipment.slug))
        if meas.equipment.slug == 'narda' or meas.equipment.slug == "occupancy_hp":
            print('get meta nra and hp')
            meta = [
                ('Filetype', 'BANDSCAN'),
                ('LocationName', kernel.workstation.name),
                ('Latitude',
                 self.multi_replacer(str(self.floating_converter(kernel.workstation.latitude))).replace(",", ".") + "N"),
                ('Longitude',
                 self.multi_replacer(str(self.floating_converter(kernel.workstation.longitude))).replace(",", ".") + "E"),

            ]


        else:
            #print('get meta except nra and hp')
            meta = [
                ('LocationName', kernel.workstation.name),
                ('Latitude', self.multi_replacer(str(self.floating_converter(kernel.workstation.latitude))) + "N"),
                ('Longitude', self.multi_replacer(str(self.floating_converter(kernel.workstation.longitude))) + "E"),
                ('Date', self.measure_run.start_at.strftime("%Y-%m-%d")),
            ]
        #print("getting meta")
        return self.alter_meta(meta)
