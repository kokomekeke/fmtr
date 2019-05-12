import logging

import eventlet

from app.version import __version__
from collections import namedtuple
from datetime import datetime
from decimal import Decimal
from functools import partial
from json import JSONEncoder as JSONEncoder2

from flask import Flask
from flask_principal import Permission, RoleNeed
from simplejson import JSONEncoder

from app.dbhandler import DbHandler
from app.dbseeder import DbSeeder
from app.kernel import KernelRegistry
from app.kernel import Server
from app.kernel import FmeterShell

logger = logging.getLogger(__name__)


def kernel():
    """
    Used for retrieving Kernel instance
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


# Add main logger file, from debug log.
flask_app = Flask(__name__)

EquipmentNeed = namedtuple('equipment', ['method', 'value'])
AllViewNeed = partial(EquipmentNeed, 'view', 'all')
AllCreateNeed = partial(EquipmentNeed, 'create', 'all')
AllModifyNeed = partial(EquipmentNeed, 'modify', 'all')
AllDeleteNeed = partial(EquipmentNeed, 'delete', 'all')
AllRunNeed = partial(EquipmentNeed, 'run', 'all')
AllScheduleNeed = partial(EquipmentNeed, 'schedule', 'all')
AllExportNeed = partial(EquipmentNeed, 'export', 'all')

EquipmentNeed = namedtuple('equipment', ['method', 'value'])
EquipmentViewNeed = partial(EquipmentNeed, 'view')
EquipmentCreateNeed = partial(EquipmentNeed, 'create')
EquipmentModifyNeed = partial(EquipmentNeed, 'modify')
EquipmentDeleteNeed = partial(EquipmentNeed, 'delete')
EquipmentRunNeed = partial(EquipmentNeed, 'run')
EquipmentScheduleNeed = partial(EquipmentNeed, 'schedule')
EquipmentExportNeed = partial(EquipmentNeed, 'export')


class EquipmentPermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentPermission, self).__init__(
            EquipmentCreateNeed(str(equipment_id)),
            EquipmentRunNeed(str(equipment_id)),
            EquipmentScheduleNeed(str(equipment_id)),
            EquipmentModifyNeed(str(equipment_id)),
            EquipmentDeleteNeed(str(equipment_id)),
            EquipmentExportNeed(str(equipment_id)),
        )


class EquipmentViewPermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentViewPermission, self).__init__(
            EquipmentViewNeed(str(equipment_id))
        )


class EquipmentSchedulePermission(Permission):
    def __init__(self, equipment_id):
        super(EquipmentSchedulePermission, self).__init__(
            EquipmentScheduleNeed(str(equipment_id))
        )


administrator_permission = Permission(
    RoleNeed('administrator'),
    AllViewNeed(),
    AllCreateNeed(),
    AllModifyNeed(),
    AllDeleteNeed(),
    AllRunNeed(),
    AllScheduleNeed(),
    AllExportNeed()
)
operator_permission = Permission(
    RoleNeed('operator'),
    AllViewNeed(),
    AllRunNeed(),
    AllScheduleNeed(),
    AllExportNeed()
)
all_view_permission = Permission(AllViewNeed())
all_run_permission = Permission(AllRunNeed())
all_schedule_permission = Permission(AllScheduleNeed())
all_create_permission = Permission(AllCreateNeed())
all_modify_permission = Permission(AllModifyNeed())
all_delete_permission = Permission(AllDeleteNeed())
all_export_permission = Permission(AllExportNeed())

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
    from app.models import Antenna
    from app.models import Equipment
    from app.models import Workstation
    from app.models import User
    from app.models import Measure
    from app.models import MeasureRun
    from app.models import MeasureResult
    from app.models import Schedule
    from app.models import ScheduleMeasure
    from app.models import ScheduledJob
    template = flask_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)


dbseed = DbSeeder(flask_app, kernel_registry)
shell = FmeterShell(flask_app, kernel_registry, make_context=lambda: dict(flask_app=flask_app))
server = Server(flask_app, kernel_registry)

__all__ = [
    '__version__'
]