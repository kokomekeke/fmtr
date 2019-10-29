from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectMultipleField
from wtforms.validators import DataRequired, InputRequired


from fmeter.models import Equipment
from fmeter.models import db_session


def equipments():
    return db_session.query(Equipment).all()

# def name_validator(form, field):
#         print("MÁR LÉTEZŐK", fmeter.kernel().service("db").session.query(Antenna.name).all())
#
#         if field.data in fmeter.kernel().service("db").session.query(Antenna.name).all():
#             raise ValidationError('A mezőnek egyedinek kell lennie')
#TODO:Lhet hogy a uniqeness jó lenne,jelenleg a jól ismert detachedInsctanceError maitt esélyem sincs kiqueryzni,és egyébként se igazán működik ez a validator,lehet hogy hátra kéne mozgtani db szintig,és ott ellenőrizni.


class AntennaForm(FlaskForm):

    name = StringField(label='Name', validators=[DataRequired('Name field is required')])
    k_factor = StringField('K factor', validators=[InputRequired('K factor field is required')])
    equipments = QuerySelectMultipleField(
                    label='Equipments',
                    validators=[],
                    query_factory=equipments,
                    get_pk=lambda x: x.id,
                    get_label=lambda x: x.name,
                    default=1
                 )



