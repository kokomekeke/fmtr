from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired, IPAddress
from app.models import Antenna


def antennas():
    print("returing antennas for equipments")
    return Antenna.query.all()


class EquipmentForm(FlaskForm):
    print("equipment form")
    name = StringField('Eszköz név', validators=[DataRequired('Name field is required')])
    ip_addr = StringField('Ip cím', validators=[DataRequired('Ip field is required'), IPAddress('Not valid ip address')])
    port = StringField('Port', validators=[DataRequired('Port field is required')])
    is_working = BooleanField('Aktív')
    antennas = QuerySelectMultipleField('Antennák', validators=[],
                               query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
