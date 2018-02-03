from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField,IntegerField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired,InputRequired,NumberRange
from app.models import Equipment
from app import kernel
from flask import current_app

def equipments():
    current_app.logger.info(kernel().service("db").session.query(Equipment.name).all())
    return kernel().service("db").session.query(Equipment).all()


class GlobalsForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired('Name field is required')])
    k_factor = IntegerField('K factor', validators=[ InputRequired('K factor field is required'), NumberRange(min=-10000, max=30000000)])
    equipments = QuerySelectMultipleField('Equipments', validators=[],
                               query_factory=equipments, get_pk=lambda x: x.id, get_label=lambda x: x.name)



