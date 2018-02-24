print('IMPORT APP.EXPORTERS.MASS_MEASUREMENT')
import glob
import os.path
import threading
import zipfile
from datetime import datetime
from mimetypes import MimeTypes

import jsonpickle
from flask import send_file
from flask import current_app

import app
from app.label_map import LabelMap
from app.measurements import base as measurements_base
from app.models import MeasureResult
from app.models import MeasureRun
from app.models import Measure
from app.models import db_session

kernel = app.kernel()

class MassMeasurementExport:
    EXPORT_FOLDER = 'exports'


    def __init__(self, measure_id, from_time=None, to_time=None):
        current_app.logger.info('Start exporter from measure run[%s]' % measure_id)
        self.measure = db_session.query(MeasureRun).get(measure_id)
        self.from_time = from_time
        self.to_time = to_time
        self.file = None

    def multi_replacer(self, replaceable_string, replacer_list=("[", "]", " "), replaceable=""):
        for replacement in replacer_list:
            replaceable_string = replaceable_string.replace(replacement, replaceable)
        return replaceable_string

    def export_in_thread(self, ids_to_include=None, to_zip=True):
        #print("now exporting in thread")
        thread = threading.Thread(target=self.export, args=[ids_to_include, to_zip])
        thread.daemon = True
        thread.run()
        #print("sterted Thread")
    def download_response(self):
        current_app.logger.info("Downloading normal")
        file_name = self.file.name
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def download_response_zipped(self):
            current_app.logger.info("Downloading export zipped")
            file_name = (self.file.name).replace(".csv", ".zip")
            mime_type = MimeTypes().guess_type(file_name)

            return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)
