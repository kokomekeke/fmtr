from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField,IntegerField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired,InputRequired
from app.models import Equipment



def equipments():
    print("returning equipment lis for antenna")
    return Equipment.query.all()


class AntennaForm(FlaskForm):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("antenna form")
    name = StringField('Name', validators=[DataRequired('Name field is required')])
    k_factor = StringField('K factor', validators=[InputRequired('K factor field is required')])
    equipments = QuerySelectMultipleField('Equipments', validators=[],
                               query_factory=equipments, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)



