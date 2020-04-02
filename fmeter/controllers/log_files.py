import base64
import os

from flask import (
    jsonify,
    url_for,
    request,
    send_file
)
from flask_classful import route

from . import Controller
from fmeter.utils import tail


class LogFileController(Controller):
    route_base = '/api/log-files/'

    def index(self):
        path = self.app.config['LOG_FOLDER']
        files = []

        # r=root, d=directories, f = files
        for r, d, f in os.walk(path):
            for file in f:
                if '.log' in file:
                    path = os.path.join(r, file)
                    encoded_url_parameter = base64.urlsafe_b64encode(
                        path.encode('ascii')
                    )

                    if os.path.getsize(path) != 0:
                        files.append({
                            'name': file,
                            'url': url_for('LogFileController:get', file_path_encoded=encoded_url_parameter)
                        })

        return jsonify(sorted(files, key=lambda k: k['name']))

    def get(self, file_path_encoded: str):
        line_count = int(request.args.get('line_count', 200))

        path = base64.b64decode(file_path_encoded)

        with open(path, 'r') as f:
            return jsonify({
                'path': path,
                'name': os.path.basename(path),
                'size': os.path.getsize(path),
                'content': tail(f, line_count),
                'download_link': url_for('LogFileController:download', file_path_encoded=file_path_encoded)
            })

    @route('/<file_path_encoded>/download')
    def download(self, file_path_encoded):
        path = base64.b64decode(file_path_encoded).decode('ascii')
        return send_file(
            path,
            mimetype='text/plain',
            as_attachment=True
        )
