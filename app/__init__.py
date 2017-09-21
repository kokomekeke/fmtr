from flask import Flask, request, url_for
from app.kernel import Server, Shell
from app.dbseeder import DbSeeder
from simplejson import JSONEncoder
from json import JSONEncoder as JSONEncoder2
from datetime import datetime
from decimal import Decimal
import logging
from werkzeug.debug import DebuggedApplication
logging.basicConfig(format='%(asctime)s %(message)s', datefmt='%m/%d/%Y %I:%M:%S %p')
class KernelRegistry:
    commands = {}
    current_kernel = None

    def set_current_kernel(self, _kernel):
        self.current_kernel = _kernel

    def get_current_kernel(self):
        return self.current_kernel

kernel_registry = KernelRegistry()


def kernel():
    global kernel_registry
    return kernel_registry.get_current_kernel()


flask_app = Flask(__name__)
server = Server(flask_app, kernel_registry)
dbseed = DbSeeder(flask_app, kernel_registry)
shell = Shell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))


""" Module that monkey-patches json module when it's imported so
JSONEncoder.default() automatically checks for a special "to_json()"
method and uses it to encode the object if found.
"""


def _default(self, obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return obj.__float__()

    try:
        return getattr(obj.__class__, "to_json", _default.default)(obj)
    except Exception as e:
        return str(obj)

_default.default = JSONEncoder.default  # Save unmodified default.
JSONEncoder.default = _default  # replacement
JSONEncoder2.default = _default  # replacement

def render_without_request(template_name, **template_vars):
    template = flask_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)
