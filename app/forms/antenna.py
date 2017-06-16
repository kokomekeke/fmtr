from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired
from app.models import Equipment


def equipments():
    return Equipment.query.all()


class AntennaForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired('Name field is required')])
    k_factor = DecimalField('K factor', validators=[DataRequired('K factor field is required')], places=None)
    equipments = QuerySelectMultipleField('Equipments', validators=[],
                               query_factory=equipments, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
