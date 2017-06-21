from flask_wtf import FlaskForm
from wtforms import SelectField, DateTimeField, IntegerField
from wtforms.validators import DataRequired, InputRequired, Optional
from app.models import Schedule


class SchedulerForm(FlaskForm):
    def validate_type(self, field):
        if field.data == 'interval':
            self.start_date.validators.append(DataRequired('Start Date is required.'))
            self.end_date.validators.append(DataRequired('End Date is required.'))
            self.period_value.validators.append(DataRequired('Period is required.'))
            self.period_unit.validators.append(DataRequired('Period Unit is required.'))

        if field.data == 'date':
            self.run_date.validators.append(DataRequired('Run Date is required.'))

    type = SelectField('Type', validators=[DataRequired('Type is required.')], choices=Schedule.TYPES,
                       default='interval')

    run_date = DateTimeField('Run Date')
    start_date = DateTimeField('Start Date')
    end_date = DateTimeField('End Date')

    period_value = IntegerField('Period Value', default=1)
    period_unit = SelectField('Period Unit', choices=[
        ('seconds', 'seconds'),
        ('minutes', 'minutes'),
        ('hours', 'hours'),
        ('days', 'days'),
        ('weeks', 'weeks')
    ], default='days')
