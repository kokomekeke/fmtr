from datetime import datetime

from sqlalchemy import asc

import fmeter
from fmeter.common import LoggableMixin
from fmeter.models import MeasureResult, Workstation, Equipment, Antenna
from fmeter.models import MeasureRun, Measure, db_session

kernel = fmeter.get_kernel()
socket = fmeter.get_kernel().socketio


class ExporterDataAccessObject(LoggableMixin):
    """
    Export adathozzaferesi objektum.
    """

    def __init__(self, equipment):
        super().__init__()
        self.equipment = equipment

    @property
    def log_name(self) -> str:
        return 'export-dao'

    def fetch_measure_runs(self, from_time: datetime, to_time: datetime, measure_seq: list):
        self.logger.info('query measure-runs equipment=%s from=%s, to=%s, measure_ids=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure_seq
        ))
        measure_runs = self.equipment.filter_measure_runs(
            to_time=to_time,
            from_time=from_time,
            measure_seq=measure_seq
        )
        return measure_runs

    def fetch_measures(self, from_time: datetime, to_time: datetime, measure_seq: list):
        self.logger.info('query measures equipment=%s from=%s, to=%s, measure_ids=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure_seq
        ))
        measures = self.equipment.filter_measures(
            from_time=from_time,
            to_time=to_time,
            measure_seq=measure_seq
        )
        return measures

    def fetch_measure_runs_by_measure(self, measure, from_time: datetime, to_time: datetime):
        self.logger.info('query measure-runs by measure equipment=%s, measure=%s from=%s, to=%s ...' % (
            self.equipment.slug,
            measure.name,
            from_time,
            to_time
        ))
        measure_runs = measure.get_measure_runs_by_interval(
            from_ts=from_time,
            to_ts=to_time
        )
        return measure_runs

    def fetch_measure_results_by_measure_run(self, measure_run: MeasureRun):
        self.logger.info('query measure-results by measure-run equipment=%s, run=%s ...' % (
            self.equipment.slug,
            measure_run.start_at
        ))
        return measure_run.results_query

    def fetch_measure_by_measure_run(self, measure_run: MeasureRun):
        self.logger.info('query measure by measure-run equipment=%s, run=%s ...' % (
            self.equipment.slug,
            measure_run.start_at
        ))
        return db_session.query(MeasureRun).filter_by(id=measure_run.id).one().measure

    def fetch_measure(self, measure_id):
        return db_session.query(Measure).get(id=measure_id).one()

    def fetch_measure_results_by_measure(self, measure: Measure, from_time: datetime, to_time: datetime):
        self.logger.info('query measure-results equipment=%s from=%s, to=%s, measure=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure.name
        ))
        measure_results = measure.get_measure_results_by_interval(
            from_ts=from_time,
            to_ts=to_time
        ).order_by(asc(MeasureResult.created_at))
        return measure_results