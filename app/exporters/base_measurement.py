import glob
import os.path
import threading
import zipfile
from datetime import datetime
from mimetypes import MimeTypes

from flask import send_file, current_app

import app
from app.label_map import LabelMap
from app.measurements.base import Measure as MeasureService
from app.models import MeasureResult, Workstation
from app.models import MeasureRun, Measure, db_session

kernel = app.kernel()


class BaseMeasurementExport:

    def __init__(self, measure_run_id, from_time=None, to_time=None):
        current_app.logger.info('Start exporter for measure run[%s]' % measure_run_id)
        self.measure_run = db_session.query(MeasureRun).get(measure_run_id)
        self.from_time = from_time
        self.to_time = to_time
        self.file = None

    def download_response(self):
        """
        Download export HTTP response
        :return:
        """
        file_name = self.file.name
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def download_response_zipped(self):
        """
        Download exports zipped HTTP response
        :return:
        """
        file_name = (self.file.name).replace(".csv", ".zip")
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def get_exports_list(self):
        """
        List exports on the file system.
        :return: List of available exports.
        """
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

        exports.sort(
            key=lambda export: export['stat'].st_ctime,
            reverse=True
        )

        return exports

    def export_in_thread(self, **kwargs):
        """
        Process export in a separate thread.
        :param kwargs:
        :return:
        """
        thread = threading.Thread(target=self.export, kwargs=kwargs)
        thread.daemon = True
        thread.run()

    def export(self, from_time=None, to_time=None, to_zip=True):
        """
        Process data and make exports
        :param from_time: Start time of the export
        :param to_time: End time of the export
        :param to_zip: Generate zipped data
        :return:
        """
        file_name = self._generate_file_name()
        export_path = self._get_export_path()

        workstation_entity = self.workstation
        measure_entity = db_session.query(Measure).get(self.measure_run.measure_id)
        measure_run_entity = db_session.query(MeasureRun).get(self.measure_run)
        label_map = LabelMap.get_label_value_map('narda_export', self.measure_run.measure.configuration)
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

        measure_service = kernel.service(measure_entity.slug)

        data_header = self._create_header(
            workstation=workstation_entity,
            measure_run=measure_run_entity,
            measure_service=measure_service
        )

        data_items = self._get_results(
            measure_entity=measure_entity,
            from_time=from_time,
            to_time=to_time,
            measure_service=measure_service
        )

        with self._open_file(export_path, file_name):
            for value in data_header:
                self.file.write("%s: %s\n" % (value[0], value[1]))
            self.file.write("\n")
            for result in data_items:
                self.file.write("%s,%s,%s\n" % (str(result[0]), str(result[1]), str(result[2])))
        if to_zip:
            zip_file_name = file_name.replace(".csv", ".zip")
            zip_file_name = os.path.join(export_path, zip_file_name)
            zip_name = zipfile.ZipFile(zip_file_name, "w", zipfile.ZIP_DEFLATED)

            zip_name.write(os.path.join(export_path, file_name), file_name)

    def _get_results(self, measure_entity: Measure, measure_service: MeasureService, from_time=None, to_time=None):
        """
        Create data from export items
        :param measure_entity:
        :param from_time:
        :param to_time:
        :return: Array of results
        """
        results = []

        kernel.app.logger.warning('Export measurement %s ...' % self.measure_run.measure.equipment.slug)
        kernel.app.logger.info('Configuration: %s ...' % measure_entity.configuration)

        if from_time and to_time:
            measure_run_results = self.measure_run.results.filter(
                MeasureResult.created_at > self.from_time,
                MeasureResult.created_at < self.to_time)
        else:
            measure_run_results = self.measure_run.results

        for measure_result in measure_run_results:
            results.append(measure_service.generate_export_item(measure_result=measure_result))

        return results

    def _create_header(self, workstation: Workstation, measure_run: MeasureRun, measure_service: MeasureService):
        """
        Create export header data.
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """
        return measure_service.generate_export_header(measure_run=measure_run)

    def _get_export_path(self, measure_run: MeasureRun):
        """
        Determine export root folder
        :param measure_run: Measure run entity
        :return: Export path
        """
        return os.path.join(kernel.app.config['EXPORT_FOLDER'], str(measure_run.id))

    def _generate_file_name(self):
        """
        Generate export file name
        :return: Generated export file name based on export date.
        """
        return "%s.csv" % datetime.now().strftime('%Y_%m_%d_%H_%M_%S')

    def _open_file(self, path, name, mode='w'):
        """
        Open file for export.
        :param path: Root path of the file
        :param name: File name
        :param mode: Write mode
        :return: File handler
        """
        os.makedirs(path, exist_ok=True)
        return open(os.path.join(path, name), mode, encoding='utf-8')
