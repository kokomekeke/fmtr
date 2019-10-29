import itertools
from datetime import datetime

from flask import Blueprint, jsonify, request, current_app
from sqlalchemy import desc

from fmeter.measurements.base import MeasureService
from fmeter.models import db_session, MeasureResult, Measure, MeasureRun

blueprint = Blueprint(
    'data',
    __name__,
    template_folder='../templates',
    url_prefix='/result'
)


class MeasureResultFilterBuilder:

    def __init__(self, args):
        self.equipment = args.get('equipment_id', None)
        self.measure = args.get('measure_id', None)
        self.start = args.get('start', None)
        self.end = args.get('end', None)

    def to_dict(self):
        return dict(
            equipment_id=self.equipment,
            measure_id=self.measure,
            start=self.start,
            end=self.end,
        )

    def build(self):
        filters = []
        if self.equipment is not None:
            filters.append(Measure.equipment_id == self.equipment)
        if self.measure is not None:
            filters.append(Measure.id == self.measure)
        if self.start is not None:
            filters.append(MeasureResult.created_at > self.start)
        if self.end is not None:
            filters.append(MeasureResult.created_at < self.end)
        return filters


@blueprint.route("/", methods=['GET'])
def api_data():
    limit = request.args.get('limit', 100)
    offset = request.args.get('offset', 0)
    key = request.args.get('key', 'data')

    b = MeasureResultFilterBuilder(request.args)

    result = db_session.query(MeasureResult) \
        .join(MeasureRun) \
        .join(Measure) \
        .filter(*b.build()) \
        .order_by(desc(MeasureResult.created_at)) \
        # .limit(limit) \

    # .offset(offset)

    def sort_time(element):
        # return element['x']
        return datetime.strptime(element['x'], MeasureService.TIMESTAMP_FORMAT)

    def filter_time(element):
        timestamp = datetime.strptime(element['x'], MeasureService.TIMESTAMP_FORMAT)
        start = request.args.get('start', datetime.min)
        end = request.args.get('end', datetime.now())
        return start <= timestamp and timestamp <= end

    current_app.logger.info('Filtered %s measure-results', result)

    paginated_result = result.paginate(offset, limit, False).items

    sliced_result = itertools.chain.from_iterable([r.visualization_data[key] for r in paginated_result])

    span_filtered_result = filter(filter_time, sliced_result)

    final_result = list(span_filtered_result)

    final_result.sort(key=sort_time)

    return jsonify(final_result)
