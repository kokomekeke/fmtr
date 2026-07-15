import json
import math
from collections import OrderedDict
from sqlalchemy import desc, asc
import datetime
import jsonpickle
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from jsonpickle import decode
from sqlalchemy.orm import relationship, scoped_session, backref
from sqlalchemy.types import (
    Boolean,
    Unicode,
    Float,
    LargeBinary
)
# from werkzeug.security import generate_password_hash, check_password_hash
import fmeter
from fmeter.label_map import LabelMap
from fmeter.common import AddressPeel


try:
    db = fmeter.get_kernel().service('db')  # type: SQLAlchemy
    db_session = fmeter.get_kernel().service('db_session')  # type: DbHandler
except:
    db = SQLAlchemy(fmeter.flask_app)
    session_factory = db.create_session(options={
        'bind': db.engine.execution_options(echo=True, echo_pool=True),
        'expire_on_commit': True,
        'autocommit': False,
        'autoflush': True
    })
    db_session = scoped_session(session_factory)

equipment_antennas = db.Table(
    'equipment_antennas',
    db.metadata,
    db.Column('antenna_id', db.Integer, db.ForeignKey('antennas.id')),
    db.Column('equipment_id', db.Integer, db.ForeignKey('equipments.id'))
)

equipment_instruments = db.Table(
    'equipment_instruments',
    db.metadata,
    db.Column('instrument_id', db.Integer, db.ForeignKey('instruments.id')),
    db.Column('equipment_id', db.Integer, db.ForeignKey('equipments.id'))
)


class ModelJsonable:
    def to_json(self, additional_attributes=None, blacklisted_attributes=None):

        if blacklisted_attributes is None:
            blacklisted_attributes = []

        if additional_attributes is None:
            additional_attributes = []

        result = {}
        for key in self.__mapper__.c.keys():
            if key not in blacklisted_attributes:
                result[key] = getattr(self, key)

        for key in additional_attributes:
            if hasattr(self, key) and key not in blacklisted_attributes:
                result[key] = getattr(self, key)

        return result


class BackupState:
    """
    Used for indicating the backup state of a given record
    """
    DEFAULT = 0
    SUCCESS = 1
    FAILED = 2


class EquipmentRoles(db.Model, ModelJsonable):
    __tablename__ = 'equipment_roles'
    id = db.Column(db.Integer(), primary_key=True, autoincrement=True)
    role_id = db.Column(db.Integer(), db.ForeignKey('roles.id'), primary_key=True)
    equipment_id = db.Column(db.Integer(), db.ForeignKey('equipments.id'), primary_key=True)

    can_view = db.Column(db.Boolean(), default=True)
    can_create = db.Column(db.Boolean(), default=True)
    can_modify = db.Column(db.Boolean(), default=True)
    can_delete = db.Column(db.Boolean(), default=True)
    can_run = db.Column(db.Boolean(), default=True)
    can_schedule = db.Column(db.Boolean(), default=True)
    can_export = db.Column(db.Boolean(), default=True)


class Workstation(db.Model, ModelJsonable):
    __tablename__ = 'workstations'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255))
    slug = db.Column(db.String(255))
    latitude = db.Column(db.String(50))
    longitude = db.Column(db.String(50))
    measures = relationship('Measure')
    equipments = relationship('Equipment', lazy='joined')
    location_name = db.Column(db.String(255))
    error_reporting_email = db.Column(db.String(255))
    error_reporting_tel = db.Column(db.String(255))

    @property
    def queue_ids(self) -> list:
        """
        :return: set of queue ids
        """
        queues = set()  # using set to avoid duplicate queues

        for equipment in self.equipments:
            queues.add(equipment.que_id)

        return list(queues)


class Equipment(db.Model, ModelJsonable):
    __tablename__ = 'equipments'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    que_id = db.Column(db.Integer)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    slug = db.Column(db.String(255))
    permissions = relationship('EquipmentRoles', backref='equiment', primaryjoin=id == EquipmentRoles.equipment_id)
    is_working = db.Column(db.Boolean(), default=False)
    visa_addr = db.Column(db.String(52))  # TODO: Migrálni a Instrument táblába
    port = db.Column(db.String(20))
    visible = db.Column(db.Boolean(), default=True)

    antennas = relationship(
        "Antenna",
        secondary=equipment_antennas,
        back_populates="equipments", lazy='joined',
        cascade='all'
    )
    instruments = relationship(
        "Instrument",
        secondary=equipment_instruments,
        back_populates="equipments", lazy='joined',
        cascade='all'
    )

    # Relationships
    roles = db.relationship('Role', secondary='equipment_roles')

    @property
    def first_run(self):
        first_measure_query = db_session.query(Measure).filter_by(equipment_id=self.id).order_by(
            'created_at desc').limit(1)
        if first_measure_query.count() > 0:
            first_measure_time = first_measure_query.first().created_at
            return first_measure_time
        else:
            return not datetime.datetime.now()

    @property
    def number_of_measures(self):
        return db_session.query(Measure).filter_by(major=True).join(Equipment).filter(Equipment.id == self.id).count()

    def filter_measure_runs(self, measure_seq, from_time: datetime, to_time: datetime, run_order_by=None):
        """
        Adott meres tipusra leszuri a kezdo es veg idopontkent megadott meres futtatasokat, ha azonositojuk benne van
        a megadott szekvenciaban
        :param measure_seq:
        :param from_time: Kezdo idopont
        :param to_time: Veg idopont
        :return: Meres futtatasok.
        """
        measure_runs = db_session.query(MeasureRun).join(Measure).join(Equipment).filter(*[
            # Measure.equipment_id == self.id,
            MeasureRun.measure_id.in_(measure_seq),
            MeasureRun.start_at >= from_time,
            MeasureRun.start_at <= to_time,
        ]).distinct(MeasureRun.id).order_by(asc(MeasureRun.id if run_order_by is None else run_order_by))

        return measure_runs

    def filter_measures(self, from_time: datetime, to_time: datetime, measure_seq=None):
        """
        Adott meres tipusra leszuri a kezdo es veg idopontkent megadott meres futtatasokat, ha azonositojuk benne van
        a megadott szekvenciaban
        :param measure_seq:
        :param from_time: Kezdo idopont
        :param to_time: Veg idopont
        :return: Meres futtatasok.
        """
        if measure_seq is None:

            measures = db_session.query(Measure).join(MeasureRun).join(Equipment).filter(*[
                Measure.equipment_id == self.id,
                MeasureRun.start_at >= from_time,
                MeasureRun.start_at <= to_time,
                Measure.major == True,
            ]).distinct(Measure.id).order_by(asc(Measure.id))
        else:
            measures = db_session.query(Measure).join(MeasureRun).join(Equipment).filter(*[
                Measure.equipment_id == self.id,
                Measure.id.in_(measure_seq),
                MeasureRun.start_at >= from_time,
                MeasureRun.start_at <= to_time,
                Measure.major == True,
            ]).distinct(Measure.id).order_by(asc(Measure.id))

        return measures

    def __str__(self):
        return str(self.name)

    @property
    def ip_addr(self):
        """
        :return: For migratation ( we renamed ip_addr col in DB )
        """
        return self.visa_addr

    @property
    def board_type_req(self):
        """
        :return: Type of Connection
        """
        return AddressPeel(self.visa_addr).get_board_type()

    @property
    def peeled_addr(self):
        """
        :return: Peeled VISA address
        """
        return AddressPeel(self.visa_addr).addr_peel()

    @property
    def board_num(self):
        """
        :return: Board number determined
        """
        return AddressPeel(self.visa_addr).get_board_no()

    @property
    def code(self):
        """
        :return: Code name of the Equipment, eg.: "ESMB-FFT"
        """
        return self.name.split(" ")[0]

    @property
    def detailed_name(self):
        """
        :return: Detailed name of the equipment
        """
        return " ".join(self.name.split(" ")[1:])


class Antenna(db.Model, ModelJsonable):
    __tablename__ = 'antennas'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    k_factor = db.Column(db.Float(precision=11))
    a = db.Column(db.Float(precision=11))
    b = db.Column(db.Float(precision=11))
    equipments = relationship(
        "Equipment",
        secondary=equipment_antennas,
        back_populates="antennas",
        cascade='all')
    workstation = relationship('Workstation')

    def __repr__(self):
        return 'antenna-' + str(self.id)

    def __str__(self):
        return str(self.name)

    @staticmethod
    def no_input_antenna():
        # TODO: kocskázatos, ha seed változik, ez is.
        # return db_session.query(Antenna).filter_by(workstation_id=fmeter.get_kernel().workstation.id).order_by(
        #     desc(Antenna.id)).first()
        return db_session.query(Antenna).filter_by(name="No antenna at input").first()

    def calculate_precise_k_factor(self, frequency: float) -> float:
        k_factor = self.k_factor or 0
        a = self.a or 0
        b = self.b or 0
        return k_factor + a * math.pow(frequency / 1000000, b)


class Instrument(db.Model, ModelJsonable):
    __tablename__ = 'instruments'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    slug = db.Column(db.String(128))
    name = db.Column(db.String(255))
    visa_addr = db.Column(db.String(52))  # Ide migrálni
    parameters = db.Column(db.String(255))
    visible = db.Column(db.Boolean(), default=True)
    equipments = relationship(
        "Equipment",
        secondary=equipment_instruments,
        back_populates="instruments",
        cascade='all')
    workstation = relationship('Workstation')


    def __repr__(self):
        return 'instrument-' + str(self.slug)

    def __str__(self):
        return str(self.name)

    @staticmethod
    def no_input_antenna():
        # TODO: kocskázatos, ha seed változik, ez is.
        return db_session.query(Antenna).filter_by(workstation_id=fmeter.get_kernel().workstation.id).order_by(
            desc(Antenna.id)).first()


class GlobalVar(db.Model, ModelJsonable):
    __tablename__ = 'globalvars'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255))
    k_factor = db.Column(db.Float(precision=11))

    slug = db.Column(db.String())
    value = db.Column(db.Float(precision=11), default=0, nullable=True)

    @staticmethod
    def get(key):
        return db_session.query(GlobalVar).filter_by(slug=key).one()

    @staticmethod
    def active_variables():
        variables = db_session.query(GlobalVar).all()
        kw_variables = dict()
        for variable in variables:
            kw_variables[variable.slug] = {'label': variable.name, 'value': variable.value}
        return variables


class Measure(db.Model, ModelJsonable):
    __tablename__ = 'measures'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    measure_runs = relationship('MeasureRun', cascade="all,delete-orphan", order_by='desc(MeasureRun.start_at)')
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))
    config = db.Column(db.TEXT(convert_unicode=True))
    run_time = db.Column(db.Integer)
    name = db.Column(db.String(255), nullable=True)
    major = db.Column(Boolean(), default=True)
    created_at = db.Column(db.DateTime(timezone=False))
    # schedule = relationship("ScheduleMeasure", back_populates="measure")
    equipment = relationship("Equipment")
    schedules = relationship("Schedule", cascade="all,delete-orphan")

    can_be_deleted = db.Column(Boolean(), default=False)
    backup_state = db.Column(db.Integer, default=BackupState.DEFAULT)

    # __table_args__ = (
    #     UniqueConstraint('name', 'equipment_id', name='_measurement_uc'),
    # )

    @property
    def results_query(self):
        return db_session.query(MeasureResult).join(
            MeasureRun,
            MeasureResult.measure_run_id == MeasureRun.id).filter_by(
            measure_id=self.id
        )

    def get_measure_runs_by_interval(self, from_ts=None, to_ts=None):

        if from_ts is None and to_ts is None:
            q = db_session.query(MeasureRun).filter(*[
                MeasureRun.measure_id == self.id
            ])
        elif to_ts is None and from_ts is not None:
            end = datetime.datetime.now()
            q = db_session.query(MeasureRun).filter(*[
                MeasureRun.measure_id == self.id,
                MeasureRun.start_at >= from_ts,
                MeasureRun.start_at <= end,
            ])
        else:
            q = db_session.query(MeasureRun).filter(*[
                MeasureRun.measure_id == self.id,
                MeasureRun.start_at >= from_ts,
                MeasureRun.start_at <= to_ts,
            ])

        return q.order_by(asc(MeasureRun.start_at))

    def get_measure_results_by_interval(self, from_ts=None, to_ts=None):

        if from_ts is None and to_ts is None:
            return self.measure_runs
        elif to_ts is None and from_ts is not None:
            end = datetime.datetime.now()
            q = db_session.query(MeasureResult).join(MeasureResult.measure).filter(*[
                MeasureRun.measure_id == self.id,
                MeasureRun.start_at > from_ts,
                MeasureRun.start_at < end,
            ])
        else:
            q = db_session.query(MeasureResult).join(MeasureResult.measure).filter(*[
                MeasureRun.measure_id == self.id,
                MeasureRun.start_at > from_ts,
                MeasureRun.start_at < to_ts,
            ])

        return q.order_by(asc(MeasureResult.created_at))

    def get_label_value_map(self):
        return LabelMap.get_label_value_map(self.equipment.slug, jsonpickle.decode(self.config))

    @property
    def mapped_configuration(self):
        c = dict(**self.configuration)
        # if 'antenna' in c.keys():
        #     c['antenna'] = db_session.query(Antenna).get(c['antenna']).name

        return LabelMap.get_label_value_map(self.equipment.slug, c)

    @property
    def k_factor(self):
        if 'antenna' in self.configuration.keys():
            if 'frequency_f' in self.configuration.keys():
                return db_session.query(Antenna).get(self.configuration['antenna']).calculate_precise_k_factor(
                    frequency=self.configuration['frequency_f']
                )
            else:
                return db_session.query(Antenna).get(self.configuration['antenna']).k_factor
        else:
            return 0

    @property
    def configuration(self):
        return jsonpickle.decode(self.config)

    @configuration.setter
    def configuration(self, value):
        self.config = jsonpickle.encode(value)

    @property
    def related_measurements_map(self):
        # TODO: ezt majd service nélk, ha a related equipments végre dbben tárolodik.
        service = fmeter.get_kernel().service(self.equipment.slug)

        related_services = dict()
        if service.related_equipments is not None:
            for related_equipment in service.related_equipments.keys():
                related_id = self.configuration[service.related_equipments[related_equipment]]
                related_entity = db_session.query(Measure).get(related_id)
                related_services[related_equipment] = related_entity
        return related_services

    @property
    def measure_runs_ordered(self):
        return self.measure_runs  # .order_by(desc(MeasureRun.start_at))

    def first_run(self, from_timestamp, to_timestamp):
        return self.get_measure_runs_by_interval(
            from_ts=from_timestamp,
            to_ts=to_timestamp
        ).order_by(asc(MeasureRun.start_at)).first()

    def first_run_by_created_at(self, from_ts: datetime):
        q = db_session.query(MeasureRun).filter(*[
            MeasureRun.measure_id == self.id,
            MeasureRun.start_at >= from_ts
        ])
        return q.order_by(asc(MeasureRun.start_at)).first()

    @property
    def run_count(self):
        return db_session.query(MeasureRun).filter_by(measure_id=self.id).count()

    @property
    def schedule_count(self):
        return db_session.query(Schedule).filter(
            Schedule.id == self.id,
            Schedule.run_type == Schedule.RUN_TYPE_IMMEDIATE
        ).count()

    @property
    def last_run(self):
        q = db_session.query(MeasureRun).filter(*[
            MeasureRun.measure_id == self.id,
        ])
        return q.order_by(desc(MeasureRun.start_at)).first()

    def last_result(self, from_ts: datetime, to_ts: datetime):
        q = db_session.query(MeasureResult).join(MeasureRun.results).filter(*[
            MeasureRun.measure_id == self.id,
            MeasureResult.created_at > from_ts,
            MeasureResult.created_at < to_ts,
        ])
        return q.order_by(desc(MeasureResult.created_at)).first()

    @property
    def no_runs(self):

        return self.run_count == 0

    def frames(self, start_timestamp: datetime.datetime = None, end_timestamp: datetime.datetime = None,
               size: datetime.timedelta = datetime.timedelta(seconds=1), offset=0):
        return db_session.query(MeasureResult).join(MeasureRun).filter(
            MeasureRun.measure_id == self.id,
            MeasureResult.created_at >= start_timestamp,
            MeasureResult.created_at <= end_timestamp,
        ).order_by(asc(MeasureResult.created_at))


class MeasureRun(db.Model, ModelJsonable):
    __tablename__ = 'measure_runs'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, index=True)
    start_at = db.Column(db.DateTime(timezone=False), index=True)
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'), index=True)
    measure = relationship('Measure')
    results = relationship(
        'MeasureResult',
        backref='measure',
        # lazy='dynamic',
        # cascade="all,delete-orphan",
        primaryjoin='foreign(MeasureRun.id) == remote(MeasureResult.measure_run_id)'
    )
    serialized_parameters = db.Column(db.TEXT(convert_unicode=True))
    backup_state = db.Column(db.Integer, default=BackupState.DEFAULT)

    @property
    def ended_at(self):
        return self.start_at + datetime.timedelta(seconds=db_session.query(Measure).get(self.measure_id).run_time)

    @property
    def equipment_slug(self):
        return db_session.query(Equipment).get(self.measure.equipment_id).slug

    @property
    def parameters(self):
        if (self.serialized_parameters is None or self.serialized_parameters == ""):
            return self.measure.configuration
        else:
            return jsonpickle.decode(self.serialized_parameters)

    @parameters.setter
    def parameters(self, value):
        if (value is None):
            self.serialized_parameters = None
        else:
            self.serialized_parameters = jsonpickle.encode(value)

    @property
    def mapped_parameters(self):
        if (self.serialized_parameters is None or self.serialized_parameters == ""):
            return self.measure.get_label_value_map()
        else:
            return LabelMap.get_label_value_map(self.measure.equipment.slug, self.parameters)

    @property
    def mapped_parameters_list(self):
        return json.dumps([dict(p) for key, p in self.mapped_parameters.items()])

    @property
    def results_query(self):
        return db_session.query(MeasureResult).filter_by(
            measure_run_id=self.id
        )

    @property
    def last_result(self):
        return self.results_query.order_by(desc(MeasureResult.created_at)).first()

    def to_json(self, additional_attributes=None, blacklisted_attributes=None):

        if blacklisted_attributes is None:
            blacklisted_attributes = []

        if additional_attributes is None:
            additional_attributes = []

        result = super().to_json(additional_attributes, blacklisted_attributes)
        result['start_at'] = self.start_at.isoformat()
        return result

    def frames(self, start_timestamp: datetime.datetime = None, end_timestamp: datetime.datetime = None,
               size: datetime.timedelta = datetime.timedelta(seconds=1), offset=0):
        return self.results_query.filter(
            MeasureResult.created_at >= start_timestamp,
            MeasureResult.created_at <= end_timestamp,
        ).order_by(asc(MeasureResult.created_at))


class MeasureResult(db.Model, ModelJsonable):
    __tablename__ = 'measure_results'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, index=True)
    measure_run_id = db.Column(db.Integer, index=True)
    results = db.Column(db.TEXT(convert_unicode=True))
    chart_data = db.Column(db.TEXT(convert_unicode=True))
    serialized_additional_calculation = db.Column(db.TEXT(convert_unicode=True), default='[]')
    serialized_markers = db.Column(db.TEXT(convert_unicode=True), default='[]')
    created_at = db.Column(db.DateTime(timezone=False), index=True)
    backup_state = db.Column(db.Integer, default=BackupState.DEFAULT)

    @property
    def additional_calculation(self) -> list:
        return jsonpickle.decode(self.serialized_additional_calculation)

    @property
    def additional_calculation_map(self) -> dict:
        return {item['slug']: item['value'] for item in self.additional_calculation}

    @additional_calculation.setter
    def additional_calculation(self, value: OrderedDict):
        data = []
        for key in sorted(value.keys()):
            data.append({
                'slug':  value[key]['slug'],
                'label': value[key]['label'],
                'value': value[key]['value'],
            })
        self.serialized_additional_calculation = jsonpickle.encode(data)

    def additional_calculation_data(self, slug):
        for fragment in self.additional_calculation:
            try:
                if fragment["slug"] == slug:
                    return fragment["value"]
            except:
                continue

        return None

    @property
    def timestamp(self):
        return self.created_at.isoformat()

    @property
    def ended_at(self):
        if 'interval' in self.measure_run.parameters:
            end_timestamp = self.created_at + datetime.timedelta(seconds=int(self.measure_run.parameters['interval']))
        else:
            end_timestamp = self.created_at
        return end_timestamp.isoformat()

    @property
    def markers(self):
        # Ez itt egy Workaround:
        # Mivel a marker feature bekerulese elotti [NULL] rekordok
        # exportalasa a jsonpickle-nél akad el.
        # lsd. Issue #766
        if self.serialized_markers == None:
            return jsonpickle.decode("[]")
        else:
            return jsonpickle.decode(self.serialized_markers)

    @property
    def effective_markers(self):
        markers = self.markers
        effective = []
        for m in markers:
            if m is not None:
                effective.append(m)
        return effective

    @markers.setter
    def markers(self, value):
        self.serialized_markers = jsonpickle.encode(value)

    @property
    def measure_run(self):
        return db_session.query(MeasureRun).get(self.measure_run_id)

    @property
    def measure(self):
        return self.measure_run.measure

    @property
    def data(self):
        return jsonpickle.decode(self.results)

    @data.setter
    def data(self, value):
        self.results = jsonpickle.encode(value)

    @property
    def visualization_data(self):
        # return jsonpickle.decode(self.chart_data)
        return json.loads(self.chart_data, encoding='utf8')

    @visualization_data.setter
    def visualization_data(self, value):
        self.chart_data = jsonpickle.encode(value)

    def get_chart_data(self):
        return LabelMap.get_label_value_map(jsonpickle.decode(self.chart_data))

    def segment(self, from_timestamp: datetime.datetime, to_timestamp: datetime.datetime, data_key: str = 'data'):
        try:
            kernel = fmeter.get_kernel()
            from fmeter.measurements.base import MeasureService
            items = self.visualization_data[data_key]
            results = []

            for item in items:
                timestamp = datetime.datetime.strptime(item['x'], MeasureService.TIMESTAMP_FORMAT)

                if from_timestamp is None and to_timestamp is None:
                    kernel.logger.info('measure-result[%s] segment from start to now', self.id)
                    results.append(item)
                elif from_timestamp is None and to_timestamp is not None:
                    kernel.logger.info('measure-result[%s] segment from start to %s', self.id, to_timestamp)
                    if timestamp <= to_timestamp:
                        results.append(item)
                elif from_timestamp is not None and to_timestamp is None:
                    kernel.logger.info('measure-result[%s] segment from %s to now', self.id, from_timestamp)
                    if from_timestamp <= timestamp:
                        results.append(item)
                else:
                    kernel.logger.info('measure-result[%s] segment from %s to %s', self.id, from_timestamp,
                                       to_timestamp)
                    if from_timestamp <= timestamp and timestamp <= to_timestamp:
                        results.append(item)

            return results
        except KeyError as keye:
            kernel.logger.warning('%s is missing (available keys: %s)', str(keye), ';'.join(self.data.keys()))


class Setting(db.Model):
    """
    'settings' is a KeyValue style store
    """
    __tablename__ = 'settings'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    key = db.Column(db.TEXT(convert_unicode=True))
    value = db.Column(db.TEXT(convert_unicode=True))

    @staticmethod
    def get(key):
        record = db_session.query(Setting).filter_by(key=key).one_or_none()

        if not record:
            return None

        return record.value

    @staticmethod
    def set(key, value):
        record = db_session.query(Setting).filter_by(key=key).one_or_none()

        if not record:
            raise KeyError

        record.value = value
        db_session.commit()


class Segmentation:
    TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M:%S'

    def __init__(self, query, key='data', items=None):
        self.query = query
        self.key = key

        self._items = items

    @property
    def items(self):
        if self._items is None:
            items = []
            for r in self.query.all():
                items = items + self.map_serie(result=r)
            self._items = items
        return self._items

    def map_serie(self, result: MeasureResult):
        return [dict(x=datetime.datetime.strptime(p['x'], format=self.TIMESTAMP_FORMAT)) for p in
                result.visualization_data[self.key]]

    def __iter__(self):
        return self.items

    def __add__(self, other):
        if self.key == other.key:
            return Segmentation(query=None, key=self.key, items=self.items + other.items)
        else:
            raise KeyError('Segmentation keys mismatch')

    def __len__(self):
        return self.items[-1]['x'] - self.items[0]['x']


class Frame(ModelJsonable):

    def __init__(self, options, data):
        self._data = data
        self._options = options

    @property
    def data(self):
        if self._data is None:
            self._data = dict(
                datasets=[],
                labels=[],
                configuration={}
            )
        return self._data

    @property
    def options(self):
        if self._options is None:
            self._options = dict(
                tooltips={},
                title={},
                legend={},
                animation={},
                scales=dict(xScales=[], yScales=[]),
            )
        return self._options

    def configuration(self, **kwargs):
        configuration = dict(
            **self.data['configuration'],
            **kwargs
        )  # type: dict
        self.data['configuration'] = configuration
        return self

    def datasets(self, **kwargs):
        datasets = dict(
            **self.data['datasets'],
            **kwargs
        )  # type: dict
        self.data['datasets'] = datasets
        return self

    def labels(self, *args):
        labels = self.data['labels'] + args
        self.data['labels'] = labels
        return self

    def append_dataset(self, dataset: 'Dataset'):
        self.data['datasets'].append(dataset)
        return self

    def tooltips(self, intersect=False, enabled=True, mode='nearest', **kwargs):
        self.options['tooltips'] = dict(
            **self.options['tooltips'],
            **dict(intersect=intersect, enabled=enabled, mode=mode),
            **kwargs
        )
        return self

    def title(self, display=True, text='TitleText', **kwargs):
        self.options['title'] = dict(
            **self.options['title'],
            **dict(display=display, text=text),
            **kwargs
        )
        return self

    def legend(self, display=False, **kwargs):
        self.options['legend'] = dict(
            **self.options['legend'],
            **dict(display=display),
            **kwargs
        )
        return self

    def animation(self, duration=0, **kwargs):
        self.options['animation'] = dict(
            **self.options['animation'],
            **dict(duration=duration),
            **kwargs
        )
        return self

    def scales(self, **kwargs):
        self.options['scales'] = dict(
            **self.options['scales'],
            **kwargs
        )
        return self

    def appendHorizontalAxes(self, *args):
        self.options['scales']['xAxes'] = self.options['scales']['xAxes'] + args
        return self

    def appendVerticalAxes(self, *args):
        self.options['scales']['yAxes'] = self.options['scales']['yAxes'] + args
        return self


class Color:
    RPGBA_PATTERN = 'rgba(%s, %s, %s, %s)'
    TRANSPARENT_COLOR = 'transparent'

    @staticmethod
    def TRANSPARENT():
        return Color(name='transparent')

    def __init__(self, red=0, green=0, blue=0, alpha=1.0, name=None):
        self.red = red
        self.green = green
        self.blue = blue
        self.alpha = alpha
        if name is None:
            self.representation = Color.RPGBA_PATTERN
        else:
            self.representation = name

    def __str__(self):
        if self.representation == self.RPGBA_PATTERN:
            return 'rgba(%s, %s, %s, %s)' % (
                self.red,
                self.green,
                self.blue,
                self.alpha
            )
        else:
            return self.representation


class Dataset:

    def __init__(
            self,
            label='Label',
            title='Title',
            fill=False,
            lineTension=0,
            pointRadius=0,
            pointBorderWidth=0,
            borderWidth=1,
            pointBorderColor=str(Color.TRANSPARENT()),
            pointBackgroundColor=str(Color.TRANSPARENT()),
            borderColor=str(Color(0, 76, 153, 0.9)),
            data=None,
    ):
        if data is None:
            data = []

        self.label = label
        self.title = title
        self.fill = fill
        self.lineTension = lineTension
        self.pointRadius = pointRadius,
        self.pointBorderWidth = pointBorderWidth
        self.borderWidth = borderWidth
        self.pointBorderColor = pointBorderColor
        self.pointBackgroundColor = pointBackgroundColor
        self.borderColor = borderColor
        self.data = data


class ScheduledJob(db.Model, ModelJsonable):
    """
    'scheduled_jobs' stable holds the state for the APScheduler
    """
    __tablename__ = 'scheduled_jobs'
    query = db_session.query_property()
    id = db.Column(Unicode(191, _warn_on_bytestring=False), primary_key=True)
    next_run_time = db.Column(Float(25), index=True)
    job_state = db.Column(LargeBinary, nullable=False)


class Schedule(db.Model, ModelJsonable):
    __tablename__ = 'schedules'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    job_id = db.Column(Unicode(191, _warn_on_bytestring=False),
                       db.ForeignKey('scheduled_jobs.id', ondelete="SET NULL", onupdate="CASCADE"))
    job = relationship('ScheduledJob', lazy='joined', single_parent=True, cascade="all,delete-orphan")
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))
    equipment = relationship('Equipment')
    start_date = db.Column(db.DateTime(timezone=False))
    end_date = db.Column(db.DateTime(timezone=False))
    measure_time = db.Column(db.Integer)
    type = db.Column(db.String(30))
    run_type = db.Column(db.String(30))
    status = db.Column(Boolean(), default=False)
    # measure_metadata = db.Column(db.TEXT(convert_unicode=True))
    trigger_metadata = db.Column(db.TEXT(convert_unicode=True))
    created_at = db.Column(db.DateTime(timezone=False))
    creator = db.Column(db.Integer, db.ForeignKey('users.id'))
    # measures = relationship("Measure", secondary="schedule_measures")
    measure = relationship("Measure")
    backup_state = db.Column(db.Integer, default=BackupState.DEFAULT)

    TYPE_INFINITE = 'infinite'
    TYPES = [
        ('date', 'Pontos dátum'),
        ('interval', 'Periodikus'),
        (TYPE_INFINITE, 'Végtelen'),
    ]

    RUN_TYPE_IMMEDIATE = 'immediate'
    RUN_TYPE_SCHEDULED = 'scheduled'
    RUN_TYPES = [
        (RUN_TYPE_IMMEDIATE, 'Immediate'),
        (RUN_TYPE_SCHEDULED, 'Scheduled'),
    ]

    def get_run_type(self):
        l = [(x, y) for x, y in self.RUN_TYPES if x == self.run_type]
        if l[0]:
            return l[0][1]

        return None

    def get_type(self):
        l = [(x, y) for x, y in self.TYPES if x == self.type]
        if l[0]:
            return l[0][1]

        return None

    def get_trigger_meta(self):
        return decode(self.trigger_metadata)

    def get_type_meta(self):
        if self.type == 'interval' or self.type == 'infinite':
            trigger_meta = self.get_trigger_meta()
            period_unit_translation_table = {
                "seconds": "másodpercenként",
                "minutes": "percenként",
                "hours": "óránként",
                "days": "naponként",
                "weeks": "hetenként"
            }
            return "{} {}".format(trigger_meta['period_value'],
                                  period_unit_translation_table[trigger_meta['period_unit']])

    def to_json(self):
        result = super().to_json()
        result['measure_name'] = self.measure.name
        result['equipment_name'] = self.equipment.name
        result['next_run_time'] = datetime.datetime.fromtimestamp(
            self.job.next_run_time).isoformat(sep=" ") if self.job and self.job.next_run_time else None
        result['statusable'] = result['next_run_time'] is not None
        result['deleteable'] = self.start_date.timestamp() > datetime.datetime.now().timestamp()
        result['start_date'] = self.start_date.strftime('%Y-%m-%d %H:%M:%S')
        result['created_at'] = self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        result['end_date'] = self.end_date.isoformat() if self.end_date is not None else None
        result['type_meta_text'] = self.get_type_meta()
        result['type_translated'] = self.get_type()

        creator = db_session.query(User).filter_by(id=self.creator).one_or_none()
        if creator:
            result['creator'] = creator.info
        else:
            result['creator'] = None

        return result

    @staticmethod
    def filtered_schedules_table_data(from_time=None, to_time=None):
        q = db_session.query(Schedule)
        # q = None
        if from_time is None and to_time is None:
            q = q.outerjoin(Schedule.job) \
                .outerjoin(Schedule.measure) \
                .order_by(ScheduledJob.next_run_time.desc()) \
                .filter(Measure.name != None) \
                .filter(ScheduledJob.next_run_time != None) \
                .filter(Schedule.run_type != 'immediate')
        else:
            q = q.outerjoin(Schedule.job) \
                .outerjoin(Schedule.measure) \
                .order_by(ScheduledJob.next_run_time.desc()) \
                .filter(Measure.name != None) \
                .filter(ScheduledJob.next_run_time != None) \
                .filter(Schedule.run_type != 'immediate') \
                .filter(ScheduledJob.next_run_time > from_time.timestamp(),
                        ScheduledJob.next_run_time < to_time.timestamp())
        return q.all()


class ScheduleMeasure(db.Model, ModelJsonable):
    __tablename__ = 'schedule_measures'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'))
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    schedule = relationship("Schedule", single_parent=True, cascade="all,delete-orphan")
    measure = relationship("Measure")


class User(db.Model, UserMixin, ModelJsonable):
    __tablename__ = 'users'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True)
    password = db.Column(db.String(255))
    authenticated = db.Column(db.Boolean(), default=False)
    api_key = db.Column(db.String(), nullable=True, default=None)
    active = db.Column(db.Boolean())

    def set_password(self, password: str):
        # Removed because we use plain-text passwords
        # self.password = generate_password_hash(password)
        self.password = password

    def check_password(self, password_to_check: str) -> bool:
        # Removed because we use plain-text passwords
        # return check_password_hash(self.password, value)
        return self.password == password_to_check

    def is_active(self):
        return self.active

    def get_id(self):
        return self.id

    def __repr__(self):
        return '<User {}>'.format(self.username)

    # Relationships
    roles = db.relationship('Role', secondary='user_roles')

    @staticmethod
    def get_logged_in_users() -> list:
        users = db_session.query(User).filter_by(authenticated=True).all()
        return [user.username for user in users]

    def validate_password(self, password: str):
        """
        Plain text jelszavak ellenorzese
        #FIXME Don't use PLAIN TEXT PW
        :param password:
        :return:
        """
        return self.password == password

    @property
    def info(self):
        return dict(
            username=self.username,
        )

    def to_json(self, additional_attributes=None, blacklisted_attributes=None):
        if blacklisted_attributes is None:
            blacklisted_attributes = []

        if additional_attributes is None:
            additional_attributes = []

        blacklisted_attributes.append(['password'])
        blacklisted_attributes.append(['api_key'])

        return super().to_json(additional_attributes=additional_attributes,
                               blacklisted_attributes=blacklisted_attributes)


# Define the Role data-model
class Role(db.Model, ModelJsonable):
    __tablename__ = 'roles'
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(50), unique=True)

    equipment_roles = relationship('EquipmentRoles', backref='role', primaryjoin=id == EquipmentRoles.role_id)
    users = db.relationship('User', secondary='user_roles')

    # Define the UserRoles association table


class UserRoles(db.Model, ModelJsonable):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('users.id', ondelete='CASCADE'))
    role_id = db.Column(db.Integer(), db.ForeignKey('roles.id', ondelete='CASCADE'))

#
# class EventLogCategory(db.Model):
#     __tablename__ = "event_log_categories"
#     query = db_session.query_property()
#     id = db.Column(db.Integer, primary_key=True)
#     slug = db.Column(db.String(255))
#
#
# class EventLogType(db.Model):
#     __tablename__ = "event_log_types"
#     query = db_session.query_property()
#     id = db.Column(db.Integer, primary_key=True)
#     slug = db.Column(db.String(255))
#     category_id = db.Column(db.Integer, db.ForeignKey('event_log_categories.id'))
#


class EventType:

    DEFAULT = 0

    # System
    SERVER_STARTED = 1000
    SERVER_STOPPED = 1001
    USER_LOGGED_IN = 1002
    USER_LOGGED_OUT = 1003

    # Measure errors
    MEASURE_EXCEPTION = 2000
    QUEUE_OVERFLOW = 2001

    # Limit errors
    LIMIT_OVER = 3000
    LIMIT_UNDER = 3001

    # Resource errors
    OPEN_RESOURCE_ERROR = 4001
    COMMUNICATION_ERROR = 4002

    # Services
    DB_CLEANUP_MEASURE_DELETED = 5000

    @classmethod
    def get_name(cls, type_number):
        import inspect

        items = []
        for i in inspect.getmembers(cls):
            # Ignores anything starting with underscore
            # (that is, private and protected attributes)
            if not i[0].startswith('_'):
                # Ignores methods
                if not inspect.ismethod(i[1]):
                    items.append(i)

        for item in items:
            if item[1] == type_number:
                return item[0]

        return type_number


class Category:
    SYSTEM = [
        EventType.SERVER_STARTED,
        EventType.SERVER_STOPPED,
        EventType.USER_LOGGED_IN,
        EventType.USER_LOGGED_OUT
    ]

    RESOURCE_ERRORS = [
        EventType.OPEN_RESOURCE_ERROR,
        EventType.COMMUNICATION_ERROR
    ]

    LIMIT_ERRORS = [
        EventType.LIMIT_OVER,
        EventType.LIMIT_UNDER
    ]

    MEASURE_ERRORS = [
        EventType.MEASURE_EXCEPTION,
        EventType.QUEUE_OVERFLOW
    ]


class EventLog(db.Model, ModelJsonable):
    """
    Esemeny naplo entitas, tarolja az egyes riasztasokhoz tarsitott perzisztalt naploesemenyeket.
    """
    __tablename__ = 'event_logs'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True)

    serialized_alert = db.Column(db.TEXT(convert_unicode=True), default=None, nullable=True)
    message = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime(timezone=False))
    approved = db.Column(db.Boolean(), default=False)

    type = db.Column(db.Integer, default=EventType.DEFAULT)
    # category_id = db.Column(db.Integer, db.ForeignKey('event_log_categories.id'), index=True)
    # type_id = db.Column(db.Integer, db.ForeignKey('event_log_types.id'), index=True)

    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))
    equipment = relationship('Equipment', backref=backref("events", cascade="all,delete"))

    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    measure = relationship('Measure', backref=backref("events", cascade="all,delete"))

    run_id = db.Column(db.Integer, db.ForeignKey('measure_runs.id'))
    run = relationship('MeasureRun', backref=backref("events", cascade="all,delete"))

    result_id = db.Column(db.Integer, db.ForeignKey('measure_results.id'))
    result = relationship(MeasureResult, backref=backref("events", cascade="all,delete"))

    exception_traceback = db.Column(db.Text, nullable=True)

    @property
    def alert(self):
        return None if self.serialized_alert is None else jsonpickle.decode(self.serialized_alert)

    @alert.setter
    def alert(self, value):
        self.serialized_alert = jsonpickle.encode(value)

    def to_json(self, additional_attributes=None, blacklisted_attributes=None):

        if blacklisted_attributes is None:
            blacklisted_attributes = []

        if additional_attributes is None:
            additional_attributes = []

        d = super().to_json(
            additional_attributes=additional_attributes,
            blacklisted_attributes=blacklisted_attributes
        )

        d['timestamp'] = self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        d['alert'] = self.alert
        d['measure'] = self.measure
        d['equipment'] = self.equipment
        d['typeAsText'] = EventType.get_name(self.type)
        return d

    def __str__(self):
        return 'EventLog: %s, alert=%s, equipment=%s, measure=%s, run=%s, result=%s' % (
            self.message,
            self.alert,
            self.equipment_id,
            self.measure_id,
            self.run_id,
            self.result_id
        )
