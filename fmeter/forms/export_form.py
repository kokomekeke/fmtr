from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import SelectField, DateTimeField, IntegerField
from wtforms.validators import DataRequired
from fmeter.models import Schedule
from fmeter.forms.validators import GreaterThan, GreaterThanValue


class ExportForm(FlaskForm):
    start_date = DateTimeField(
        label='Ettől',
        validators=[
            DataRequired(message='Kezdő dátum szükséges.')
        ]
    )

    end_date = DateTimeField(
        label='Eddig',
        validators=[
            DataRequired(message='Vég dátum szükséges.')
        ]
    )
