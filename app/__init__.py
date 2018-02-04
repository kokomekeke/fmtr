import logging
from datetime import datetime
from decimal import Decimal
import logging
from logging.config import dictConfig

import coloredlogs
from werkzeug.debug import DebuggedApplication
from json import JSONEncoder as JSONEncoder2

from flask import Flask, current_app
from simplejson import JSONEncoder

from app.dbseeder import DbSeeder
from app.kernel import Server, Shell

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
    template = current_app.jinja_env.get_template(template_name)
    return template.render(**template_vars)
