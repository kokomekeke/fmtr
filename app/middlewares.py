print('IMPORT APP.MIDDLEWARES')

from flask import current_app
from werkzeug.formparser import parse_form_data
from werkzeug.wsgi import get_input_stream
from io import BytesIO

class MethodMiddleware(object):
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        if environ['REQUEST_METHOD'].upper() == 'POST':
            try:
                environ['wsgi.input'] = stream = \
                    BytesIO(get_input_stream(environ).read())
                formdata = parse_form_data(environ)[1]
                stream.seek(0)

                method = formdata.get('_method', '').upper()
                if method in ('GET', 'POST', 'PUT', 'DELETE'):
                    environ['REQUEST_METHOD'] = method
            except BaseException as e:
                current_app.logger.warning(str(e))

        return self.app(environ, start_response)