from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField,IntegerField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired,InputRequired,ValidationError
from app.models import Equipment,Antenna
import app


def equipments():
    print("returning equipment lis for antenna")
    return Equipment.query.all()
# def name_validator(form, field):
#         print("MÁR LÉTEZŐK", app.kernel().service("db").session.query(Antenna.name).all())
#
#         if field.data in app.kernel().service("db").session.query(Antenna.name).all():
#             raise ValidationError('A mezőnek egyedinek kell lennie')
#TODO:Lhet hogy a uniqeness jó lenne,jelenleg a jól ismert detachedInsctanceError maitt esélyem sincs kiqueryzni,és egyébként se igazán működik ez a validator,lehet hogy hátra kéne mozgtani db szintig,és ott ellenőrizni.


class AntennaForm(FlaskForm):

    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("antenna form")

    name = StringField('Name', validators=[DataRequired('Name field is required')])

    k_factor = StringField('K factor', validators=[InputRequired('K factor field is required')])
    equipments = QuerySelectMultipleField('Equipments', validators=[],
                               query_factory=equipments, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)



