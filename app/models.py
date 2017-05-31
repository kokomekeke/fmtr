from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship

db = SQLAlchemy()


class Workstation(db.Model):
    __tablename__ = 'workstations'
    id = db.Column(db.Integer, primary_key=True)
    workstation_name = db.Column(db.String(255))
    latitude = db.Column(db.DECIMAL(precision=11, scale=8, asdecimal=True))
    longitude = db.Column(db.DECIMAL(precision=11, scale=8, asdecimal=True))
    measures = relationship('Measure')


class Equipment(db.Model):
    __tablename__ = 'equipments'
    id = db.Column(db.Integer, primary_key=True)
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    name = db.Column(db.String(255))
    k_factor = db.Column(db.DECIMAL(precision=11, scale=2, asdecimal=True))


class Measure(db.Model):
    __tablename__ = 'measures'
    id = db.Column(db.Integer, primary_key=True)
    measureResults = relationship('MeasureResults')
    workstation_id = db.Column(db.Integer, db.ForeignKey('workstations.id'))
    config = db.Column(db.JSON(none_as_null=False))
    created_at = db.Column(db.DateTime(timezone=False))


class MeasureResult(db.Model):
    __tablename__ = 'measure_results'
    id = db.Column(db.Integer, primary_key=True)
    measure_id = db.Column(db.Integer, db.ForeignKey('measures.id'))
    result = db.Column(db.JSON(none_as_null=False))
    created_at = db.Column(db.DateTime(timezone=False))

