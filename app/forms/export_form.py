from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import SelectField, DateTimeField, IntegerField
from wtforms.validators import DataRequired
from app.models import Schedule
from app.forms.validators import GreaterThan, GreaterThanValue


class ExportForm(FlaskForm):
    start_date = DateTimeField(
        label='Kezdet',
        validators=[
            DataRequired(message='Kezdő dátum szükséges.')
        ]
    )

    end_date = DateTimeField(
        label='Vég',
        validators=[
            DataRequired(message='Vég dátum szükséges.')
        ]
    )
