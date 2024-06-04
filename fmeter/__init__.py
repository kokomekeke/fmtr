import logging
import eventlet

from fmeter.version import __version__
from datetime import datetime
from decimal import Decimal
from json import JSONEncoder as JSONEncoder2

from flask import Flask
from simplejson import JSONEncoder

from fmeter.dbseeder import DbSeeder
from fmeter.access_control import *
from fmeter.kernel import (
    KernelRegistry,
    Server,
    FmeterShell
)

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from fmeter.kernel import Kernel



logger = logging.getLogger(__name__)


def get_kernel() -> 'Kernel':
    """
    Used all over in FMeter for retrieving Kernel instance
    :return: Kernel instance
    """
    return kernel_registry.get_current_kernel()


# global kernel_registry

kernel_registry = KernelRegistry()

eventlet.monkey_patch(
    # os=True,
    # # select=True,
    # socket=True,
    # thread=True,
    # time=True,
    # psycopg=True
)

import psycogreen.eventlet
psycogreen.eventlet.patch_psycopg()


def _default(self, obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return obj.__float__()

    try:
        return getattr(obj.__class__, "to_json", _default.default)(obj)
    except AttributeError as e:
        logger.warning('wrong default on %s: %s' % (self, e))
        return str(obj)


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
    from fmeter.models import Antenna
    from fmeter.models import Equipment
    from fmeter.models import Workstation
    from fmeter.models import User
    from fmeter.models import Measure
    from fmeter.models import MeasureRun
    from fmeter.models import MeasureResult
    from fmeter.models import Schedule
    from fmeter.models import ScheduleMeasure
    from fmeter.models import ScheduledJob
    template = flask_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)


dbseed = DbSeeder(flask_app, kernel_registry)
shell = FmeterShell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))
server = Server(flask_app, kernel_registry)
__all__ = [
    '__version__'
]
