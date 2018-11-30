import traceback
from datetime import datetime, timedelta
from flask import jsonify, json
from flask import render_template, Blueprint, redirect, flash, request, url_for, current_app, abort, Response
from flask_login import login_user, login_required, logout_user, current_user
from flask_principal import Identity, identity_changed
from sqlalchemy import asc, desc

from app.models import db_session
from app.models import User
from app.models import EventLog
from app.models import Role
from app.models import Equipment

import config
import app.forms.login_form

from eth_gpib import test_resource_manager

blueprint = Blueprint(
    'eventlog',
    __name__,
    template_folder='../templates'
)


def get_event_log_body(event_log, column_separator, line_separator):
    return_string = ""
    for event in event_log:
        return_string += line_separator + str(event.id) + column_separator + \
                         event.timestamp.strftime("%Y-%m-%d %H:%M:%S") + \
                         column_separator + event.message + column_separator
        if event.equipment is not None:
            return_string += event.equipment.name + column_separator
        else:
            return_string += column_separator
        if event.measure is not None: return_string += event.measure.name
    return return_string


def get_event_log_as_csv_string(event_log):
    return_string = "id;időbélyeg;üzenet;eszköz;mérés" + get_event_log_body(event_log, ";", "\n")
    return bytes(return_string, "UTF-8")


def get_event_log_as_string(event_log):
    return_string = "id, időbélyeg, üzenet, eszköz, mérés" + get_event_log_body(event_log, ", ", "\n")
    return bytes(return_string, "UTF-8")


@blueprint.route("/eventlog/export/<string:export_format>&<string:from_date>&<string:to_date>")
def event_log_export(export_format, from_date, to_date):
    if is_date_valid(from_date) and is_date_valid(to_date):
        event_log = events_between(from_date, to_date)
        if export_format == "csv":
            return Response(b"\xEF\xBB\xBF" + get_event_log_as_csv_string(event_log), mimetype="text/csv",
                            headers={"Content-Type": "text/csv; charset=utf-8", "Content-disposition":
                                     "attachment; filename=eventlog_" + from_date + "_" + to_date + ".csv"})
        elif export_format == "plain":
            return Response(get_event_log_as_string(event_log), mimetype="text/plain",
                            headers={"Content-Type": "text/plain; charset=utf-8",
                                     "Content-disposition": "attachment; filename=event_log_" + from_date +
                                                            "_" + to_date + ".txt"})
    return "FORMAT_ERROR"


def events_between(from_date, to_date):
    return db_session.query(EventLog).filter(EventLog.timestamp.between(from_date, to_date)).order_by(
        desc(EventLog.timestamp))


def event_count_between(from_date, to_date):
    return db_session.query(EventLog).filter(EventLog.timestamp.between(from_date, to_date)).count()


def is_date_valid(date):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return False
    return True


MAX_EVENTS_TO_DISPLAY = 10000


@blueprint.route("/eventlog/", methods=["GET"])
def index():
    return render_template("event_log/index.html")


@blueprint.route("/eventlog/<string:from_date>&<string:to_date>", methods=["POST"])
def events(from_date, to_date):
    if is_date_valid(from_date) and is_date_valid(to_date):
        if event_count_between(from_date, to_date) > MAX_EVENTS_TO_DISPLAY:
            return "TOO_MANY_RECORD"
        return render_template("event_log/index.html", from_date_validated=from_date, to_date_validated=to_date)
    return "FORMAT_ERROR"


@blueprint.route("/eventlog/get_events/<string:from_date>&<string:to_date>", methods=["POST"])
def eventlog_get_events(from_date, to_date):
    return jsonify(events_between(from_date, to_date).all())