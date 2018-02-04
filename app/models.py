import datetime
from datetime import datetime

import jsonpickle
from flask import current_app
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from jsonpickle import decode
from sqlalchemy.orm import relationship
from sqlalchemy.types import Boolean, Unicode, Float, LargeBinary
from werkzeug.security import generate_password_hash, check_password_hash

import app
from app.dbhandler import DbHandler
from app.label_map import LabelMap

db = app.kernel().service('db')  # type: SQLAlchemy
db_session = DbHandler(app.kernel().app)
# db = app.kernel().service('db')  # type: SQLAlchemy
# db_session = DbHandler(kernel().app)

equipment_antennas = db.Table('equipment_antennas', db.metadata,
                              db.Column('antenna_id', db.Integer, db.ForeignKey('antennas.id')),
                              db.Column('equipment_id', db.Integer, db.ForeignKey('equipments.id'))
                              )


# equipment_globals = db.Table('equipment_globals', db.metadatprint("returning antennas for narda")a,
#     db.Column('globals_id', db.Integer, db.ForeignKey('globals.id')),
#     db.Column('equipment_id', db.Integer, db.ForeignKey('equipments.id'))
# )


class ModelJsonable():
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("modeljasonable")
    def to_json(self):  # TODO: csak szemeteli a logot, milyen infromciótartalma van?
        # print("measure class")
        # TODO: csak szemeteli a logot, milyen infromciótartalma van?
        # print("modeljsonable in to_json")    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
        # print("measure class")
        result = {}
        for key in self.__mapper__.c.keys():
            result[key] = getattr(self, key)
        current_app.logger.debug('Convert %s to json: %s' % (self, result))
        return result


class Workstation(db.Model, ModelJsonable):
    __tablename__ = 'workstations'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255))
    slug = db.Column(db.String(255))
    latitude = db.Column(db.Float(precision=11))
    longitude = db.Column(db.Float(precision=11))
    measures = relationship('Measure')
    equipments = relationship('Equipment', lazy='joined')


class Equipment(db.Model, ModelJsonable):
    __tablename__ = 'equipments'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    slug = db.Column(db.String(255))  # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("measure class")
    print(name)
    print(slug)
    is_working = db.Column(Boolean(), default=False)
    ip_addr = db.Column(db.String(32))
    port = db.Column(db.String(20))
    globals = relationship("Global")
    antennas = relationship(
        "Antenna",
        secondary=equipment_antennas,
        back_populates="equipments", lazy='joined')

    # Relationships
    roles = db.relationship('Role', secondary='equipment_roles')

    def __str__(self):
        return str(self.name)


class Antenna(db.Model, ModelJsonable):
    __tablename__ = 'antennas'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    k_factor = db.Column(db.Float(precision=11))
    equipments = relationship(
        "Equipment",
        secondary=equipment_antennas,
        back_populates="antennas")
    workstation = relationship('Workstation')

    def __str__(self):
        return str(self.name)


class Global(db.Model, ModelJsonable):
    __tablename__ = 'globals'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    # workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    # k_factor = db.Column(db.Float(precision=11))
    k_factor = db.Column(db.Float(precision=11))
    # date = db.Column((db.String(255)))
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))
    equipments = relationship(
        "Equipment",
        # secondary=equipment_globals,
        back_populates="globals")

    # workstation = relationship('Workstation')



# FIXME DLELETE THIS MOFO

class Measure(db.Model, ModelJsonable):
    __tablename__ = 'measures'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    measure_runs = relationship('MeasureRun')
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipments.id'))
    config = db.Column(db.TEXT(convert_unicode=True))
    run_time = db.Column(db.Integer)
    name = db.Column(db.String(255), default=lambda: datetime.datetime.now().strftime("%Y%m%d"))
    created_at = db.Column(db.DateTime(timezone=False))
    # schedule = relationship("ScheduleMeasure", back_populates="measure")
    equipment = relationship("Equipment")
    schedules = relationship("Schedule")

    def get_label_value_map(self):
        return LabelMap.get_label_value_map(self.equipment.slug, jsonpickle.decode(self.config))


class MeasureRun(db.Model, ModelJsonable):
    __tablename__ = 'measure_runs'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    start_at = db.Column(db.DateTime(timezone=False))
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    measure = relationship('Measure')
    results = relationship('MeasureResult', backref='measure', lazy='dynamic')


class MeasureResult(db.Model, ModelJsonable):
    __tablename__ = 'measure_results'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    measure_run_id = db.Column(db.Integer, db.ForeignKey('measure_runs.id'))
    results = db.Column(db.TEXT(convert_unicode=True))
    chart_data = db.Column(db.TEXT(convert_unicode=True))
    created_at = db.Column(db.DateTime(timezone=False))

    def get_chart_data(self):
        return LabelMap.get_label_value_map(jsonpickle.decode(self.chart_data))


class ScheduledJob(db.Model, ModelJsonable):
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
    job = relationship('ScheduledJob', lazy='joined')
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
    # measures = relationship("Measure", secondary="schedule_measures")
    measure = relationship("Measure")

    TYPES = [
        ('date', 'Exact date'), ('interval', 'Periodical')
    ]
    RUN_TYPE_IMMEDIATE = 'immediate'
    RUN_TYPE_SCHEDULED = 'scheduled'
    RUN_TYPES = [
        (RUN_TYPE_IMMEDIATE, 'Immediate'), (RUN_TYPE_SCHEDULED, 'Scheduled'),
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
        if self.type == 'interval':
            trigger_meta = self.get_trigger_meta()
            return 'runs every ' + str(trigger_meta['period_value']) + ' ' + trigger_meta['period_unit']

    def to_json(self):
        result = super().to_json()

        result['next_run_time'] = datetime.datetime.fromtimestamp(
            self.job.next_run_time) if self.job and self.job.next_run_time else None
        result['statusable'] = result['next_run_time'] is not None
        result['deleteable'] = self.start_date.timestamp() > datetime.datetime.now().timestamp()

        return result


class ScheduleMeasure(db.Model, ModelJsonable):
    __tablename__ = 'schedule_measures'
    query = db_session.query_property()
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'))
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    schedule = relationship("Schedule")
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

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, value):
        return check_password_hash(self.password, value)

    def is_active(self):
        return self.active

    def get_id(self):
        return self.id

    def __repr__(self):
        return '<User {}>'.format(self.username)

    # Relationships
    roles = db.relationship('Role', secondary='user_roles')

# Define the Role data-model
class Role(db.Model, ModelJsonable):
    __tablename__ = 'roles'
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(50), unique=True)

    equipments = db.relationship('Equipment', secondary='equipment_roles')
    users = db.relationship('User', secondary='user_roles')


class EquipmentRoles(db.Model, ModelJsonable):
    __tablename__ = 'equipment_roles'
    id = db.Column(db.Integer(), primary_key=True)
    role_id = db.Column(db.Integer(), db.ForeignKey('roles.id', ondelete='CASCADE'))
    equipment_id = db.Column(db.Integer(), db.ForeignKey('equipments.id', ondelete='CASCADE'))

# Define the UserRoles association table
class UserRoles(db.Model, ModelJsonable):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer(), primary_key=True)
    user_id = db.Column(db.Integer(), db.ForeignKey('users.id', ondelete='CASCADE'))
    role_id = db.Column(db.Integer(), db.ForeignKey('roles.id', ondelete='CASCADE'))
