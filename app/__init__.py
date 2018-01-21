import logging
from datetime import datetime
from decimal import Decimal
import logging
from werkzeug.debug import DebuggedApplication
from json import JSONEncoder as JSONEncoder2

from flask import Flask
from simplejson import JSONEncoder

from app.dbseeder import DbSeeder
from app.kernel import Server, Shell


class KernelRegistry:
    # TODO: csak szemeteli a logot, maximum külön file-ba, a debug log csatorna is használható.
    # print("kernel registry class")
    commands = {}
    current_kernel = None

    def set_current_kernel(self, _kernel):
        print("setting curent kernel", _kernel)
        self.current_kernel = _kernel

    def get_current_kernel(self):

        #logging.getLogger('app').info("getting current kernel")

        # TODO: csak szemeteli a logot, maximum külön file-ba, a debug log csatorna is használható.

        flask_app.logger.debug("getting current kernel")

        return self.current_kernel


kernel_registry = KernelRegistry()


def kernel():
    flask_app.logger.debug("kernel method")
    global kernel_registry
    return kernel_registry.get_current_kernel()


# Add main logger file, from debug log.
flask_app = Flask(__name__)
from logging.handlers import RotatingFileHandler
file_handler = RotatingFileHandler('python.log', maxBytes=1024 * 1024 * 100, backupCount=20)
file_handler.setLevel(logging.DEBUG)
flask_app.logger.setLevel(logging.DEBUG)
flask_app.logger.addHandler(file_handler)

# Fmeter package add to logging
fmeter_logger = logging.getLogger('fmeter')
fmeter_logger.setLevel(logging.DEBUG)
flask_app.logger.addHandler(fmeter_logger)
# SQL Alchemy logger add to logging
flask_app.logger.addHandler(logging.getLogger('sqlalchemy'))

flask_app.logger.info("initing flask app")
server = Server(flask_app, kernel_registry)
dbseed = DbSeeder(flask_app, kernel_registry)
shell = Shell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))

""" Module that monkey-patches json module when it's imported so
JSONEncoder.default() automatically checks for a special "to_json()"
method and uses it to encode the object if found.
"""


def _default(self, obj):
    print("in default func for init")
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
    print("render witout  reques override in init")
    template = flask_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)
