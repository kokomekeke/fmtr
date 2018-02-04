import logging
from datetime import datetime
from decimal import Decimal
from json import JSONEncoder as JSONEncoder2

from flask import current_app, Flask
from simplejson import JSONEncoder

import app
from app.dbhandler import DbHandler
from app.dbseeder import DbSeeder
from app.kernel import Server, Shell, KernelRegistry



""" Module that monkey-patches json module when it's imported so
JSONEncoder.default() automatically checks for a special "to_json()"
method and uses it to encode the object if found.
"""

def kernel():
    return kernel_registry.get_current_kernel()


kernel_registry = KernelRegistry()


def _default(self, obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return obj.__float__()

    try:
        return getattr(obj.__class__, "to_json", _default.default)(obj)
    except Exception as e:
        return str(obj)

# Add main logger file, from debug log.
flask_app = Flask(__name__)
# from logging.handlers import RotatingFileHandler
#
# file_handler = RotatingFileHandler('logs/python.log', maxBytes=1024 * 1024 * 100, backupCount=20)
# file_handler.setLevel(logging.DEBUG)
# flask_app.logger.setLevel(logging.DEBUG)
# flask_app.logger.addHandler(file_handler)

# Fmeter package add to logging
# fmeter_logger = logging.getLogger('fmeter')
# fmeter_logger.setLevel(logging.DEBUG)
# flask_app.logger.addHandler(fmeter_logger)
# SQL Alchemy logger add to logging
# flask_app.logger.addHandler(logging.getLogger('sqlalchemy'))

_default.default = JSONEncoder.default  # Save unmodified default.
JSONEncoder.default = _default  # replacement
JSONEncoder2.default = _default  # replacement


def render_without_request(template_name, **template_vars):
    from app.models import Antenna, Equipment, Workstation, User, Measure, MeasureRun, MeasureResult, Schedule, ScheduleMeasure, ScheduledJob
    template = current_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)


server = Server(flask_app, kernel_registry)
dbseed = DbSeeder(flask_app, kernel_registry)
shell = Shell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))
