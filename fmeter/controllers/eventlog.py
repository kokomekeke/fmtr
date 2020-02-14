import fmeter
from io import StringIO
import csv
from flask import make_response
from datetime import datetime, timedelta
from http import HTTPStatus
from flask import (
    jsonify,
    url_for
)
from flask import render_template, Blueprint, Response, request
from flask_babel import _
from sqlalchemy import desc

from . import BaseView

from fmeter.models import EventLog
from fmeter.models import db_session
from fmeter.models import EventType

kernel = fmeter.get_kernel()

blueprint = Blueprint(
    name='eventlog',
    import_name=__name__,
    template_folder='../templates'
)


class EventLogView(BaseView):

    route_base = '/api/event-log/'

    def index(self):

        q = self._filter_events(
            begin=request.args.get('from'),
            end=request.args.get('to'),
            event_type=int(request.args.get('type', default=EventType.DEFAULT))
        )

        p = q.paginate(
            page=request.args.get('page', 1),
            per_page=request.args.get('perPage', 1),
            error_out=False
        )

        return jsonify({
            'totalCount': p.total,
            'page':       p.page,
            'perPage':    p.per_page,
            'items':      [item.to_json() for item in p.items],
            'exportUrl':  url_for('EventLogView:export')
        })

    def get(self, id):

        event_log = db_session.query(EventLog).get(id).to_json()
        self.logger.info(f"Fetched {EventLog}")

        return jsonify(event_log)

    def delete(self, id):

        db_session.query(EventLog).get(id).delete()
        db_session.commit()

        self.logger.info(f"Deleted <EventLog[{id}]>")

        return jsonify({
            'message': _('Deleted event log')
        })

    def export(self):
        buffer = StringIO()
        cw = csv.writer(buffer)

        cw.writerows([[10, 20, 30] for i in range(10000)])
        output = make_response(buffer.getvalue())

        dt = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f'{kernel.workstation_slug}_event_log_export_{dt}'
        output.headers['Content-Disposition'] = f'attachment; filename={filename}.csv'
        output.headers['Content-type'] = 'text/csv'

        self.logger.info(f'Sending EventLog in CSV')
        return output

    def truncate(self):

        num_of_rows_deleted = db_session.query(EventLog).delete()
        db_session.commit()

        self.logger.info(f'EventLogs successfully truncated ({num_of_rows_deleted})')
        return jsonify({
            'message':          _('Event logs successfully truncated'),
            'numOfRowsDeleted': num_of_rows_deleted
        })

    @staticmethod
    def _filter_events(begin, end, event_type=EventType.DEFAULT):
        if event_type != EventType.DEFAULT:

            q = db_session.query(EventLog) \
                .filter_by(type=event_type) \
                .filter(EventLog.timestamp.between(begin, end)) \
                .order_by(desc(EventLog.timestamp))

        else:

            q = db_session.query(EventLog) \
                .filter(EventLog.timestamp.between(begin, end)) \
                .order_by(desc(EventLog.timestamp))

        return q


@blueprint.route('/api/eventlog/<int:page>')
def api_event_log(page: int = 1):

    begin = request.args.get('from')
    end = request.args.get('to')

    print(begin)
    print(end)

    event_type = int(request.args.get('type', default=EventType.DEFAULT))

    if event_type != EventType.DEFAULT:

        q = db_session.query(EventLog) \
            .filter_by(type=type) \
            .filter(EventLog.timestamp.between(begin, end)) \
            .order_by(desc(EventLog.timestamp))
    else:

        q = db_session.query(EventLog) \
            .filter(EventLog.timestamp.between(begin, end)) \
            .order_by(desc(EventLog.timestamp))

    items = q.paginate(page, 15, False).items

    return jsonify({
        'total_count': q.count(),
        'per_page': 15,
        'items': [item.to_json() for item in items]
    })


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
        if event.measure is not None:
            return_string += event.measure.name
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
    return render_template("event_log/index.html", from_date_validated=from_date, to_date_validated=to_date)


@blueprint.route("/eventlog/get_events/<string:from_date>&<string:to_date>", methods=["POST"])
def eventlog_get_events(from_date, to_date):
    if not is_date_valid(from_date) or not is_date_valid(to_date):
        return "FORMAT_ERROR"
    if event_count_between(from_date, to_date) > MAX_EVENTS_TO_DISPLAY:
        return "TOO_MANY_RECORD"
    return jsonify(events_between(from_date, to_date).all())