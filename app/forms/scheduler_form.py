from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import SelectField, DateTimeField, IntegerField
from wtforms.validators import DataRequired
from app.models import Schedule
from app.forms.validators import GreaterThan, GreaterThanValue


class SchedulerForm(FlaskForm):
    def validate_type(self, field):
        print("validating type in scheduler form with ", field)
        now = datetime.now()

        if field.data == 'interval':
            self.start_date.validators.append(DataRequired('Start Date is required.'))
            self.start_date.validators.append(GreaterThanValue(now, message='Start Date must be in the future.'))
            self.end_date.validators.append(DataRequired('End Date is required.'))
            self.end_date.validators.append(GreaterThan('start_date', message='End Date must be later than Start Date.'))
            self.period_value.validators.append(DataRequired('Period is required.'))
            self.period_unit.validators.append(DataRequired('Period Unit is required.'))

        if field.data == 'infinite':
            self.start_date.validators.append(DataRequired('Start Date is required.'))
            self.start_date.validators.append(GreaterThanValue(now, message='Start Date must be in the future.'))
            self.period_value.validators.append(DataRequired('Period is required.'))
            self.period_unit.validators.append(DataRequired('Period Unit is required.'))

        if field.data == 'date':
            self.run_date.validators.append(DataRequired('Run Date is required.'))
            self.run_date.validators.append(GreaterThanValue(now, message='Run Date must be in the future.'))

    type = SelectField(
        label='Ütemezés típusa',
        validators=[
            DataRequired('Type is required.')
        ],
        choices=Schedule.TYPES,
        default='date'
    )

    run_date = DateTimeField('Indítás időpontja')

    start_date = DateTimeField('Indítás időpontja')

    end_date = DateTimeField('Befejezés időpontja')

    period_value = IntegerField(
        label='Periodus értéke',
        default=1
    )

    period_unit = SelectField(
        label='Periodus léptéke',
        choices=[
            ('seconds', 'másodperc'),
            ('minutes', 'perc'),
            ('hours', 'óra'),
            ('days', 'nap'),
            ('weeks', 'hét')
        ],
        default='days'
    )
