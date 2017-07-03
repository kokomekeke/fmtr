import os.path
from datetime import datetime
from mimetypes import MimeTypes
import jsonpickle
from flask import send_file
import app
from app.label_map import LabelMap

kernel = app.kernel()
workstation = kernel.workstation


class BaseMeasurementExport:
    def __init__(self, measure):
        self.measure = measure
        self.file = None

    def export(self, file_path, file_name, ids_to_include=None):
        self._open_file(file_path, file_name)

        meta = self._get_meta()
        results = self.get_results(ids_to_include)

        for value in meta:
            self.file.write("%s: %s\n" % (value[0], value[1]))

        self.file.write("\n")

        for result in results:
            self.file.write("%s: %s\n" % (result[0], result[1]))

        self._close_file()

    def alter_meta(self, meta):
        map = LabelMap.getLabelValueMap(self.measure.equipment.slug, jsonpickle.decode(self.measure.config))

        return meta + [(label_value['label'], label_value['value']) for label_value in map.values()]

    def get_results(self, ids_to_include):
        results = []

        for measure_result in self.measure.measure_results:

            if ids_to_include is None or measure_result.id in ids_to_include:
                result = jsonpickle.decode(measure_result.results)

                results.append([
                    datetime.fromtimestamp(result['time']).strftime('%H:%M:%S'),
                    result['result']
                ])

        return results

    def download_response(self):
        file_name = self.file.name
        mime_type = MimeTypes().guess_type(file_name)

        return send_file(os.path.realpath(file_name), mimetype=mime_type[0], as_attachment=True)

    def _open_file(self, path, name, mode='w'):
        self.file = open(os.path.join(path, name), mode)

    def _close_file(self):
        self.file.close()

    def _get_meta(self):
        meta = [
            ('LocationName', workstation.name),
            ('Latitude', workstation.latitude),
            ('Longitude', workstation.longitude),
            ('Date', self.measure.created_at.strftime("%Y-%m-%d")),
        ]

        return self.alter_meta(meta)
