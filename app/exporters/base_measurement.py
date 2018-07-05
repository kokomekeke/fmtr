        self.equipment = equipment

class ExporterDataAccessObject(LoggableMixin):

    def __init__(self, equipment):
        super().__init__()
        self.equipment = equipment

    def fetch_measure_runs(self, from_time: datetime, to_time: datetime, measure_seq: list):
        measure_runs = self.equipment.filter_measure_runs(
            to_time=to_time,
            from_time=from_time,
            measure_seq=measure_seq
        )
        return measure_runs

    def fetch_measures(self, from_time: datetime, to_time: datetime, measure_seq: list):
        measures = self.equipment.filter_measures(
            from_time=from_time,
            to_time=to_time,
            measure_seq=measure_seq
        )
        return measures

    def fetch_measure_runs_by_measure(self, measure, from_time: datetime, to_time: datetime):
        measure_runs = measure.get_measure_runs_by_interval(
            from_ts=from_time,
            to_ts=to_time
        )
        return measure_runs

