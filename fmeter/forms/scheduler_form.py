from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import SelectField, DateTimeField, IntegerField
from wtforms.validators import DataRequired
from fmeter.models import Schedule
from fmeter.forms.validators import GreaterThan, GreaterThanValue


class SchedulerForm(FlaskForm):
    def validate_type(self, field):
        now = datetime.now()

        if field.data == 'interval':
            self.start_date.validators.append(DataRequired('Az indítás időpontja nem lehet üres!'))
            self.start_date.validators.append(GreaterThanValue(now, message='Az indítási időpontnak a jövőben kell '
                                                                            'lennie!'))
            self.end_date.validators.append(DataRequired('A befejezés időponta nem lehet üres!'))
            self.end_date.validators.append(GreaterThan('start_date', message='A befejezés időpontjának a jövőben '
                                                                              'kell lennie!'))
            self.period_value.validators.append(DataRequired('A periódus értéke nem lehet üres!'))
            self.period_unit.validators.append(DataRequired('A periódus léptéke nem lehet üres!'))

        if field.data == 'infinite':
            self.start_date.validators.append(DataRequired('A indítás időpontja nem lehet üres!'))
            self.start_date.validators.append(GreaterThanValue(now, message='Az indítási időpontnak a jövőben kell '
                                                                            'lennie!'))
            self.period_value.validators.append(DataRequired('A periódus értéke nem lehet üres!'))
            self.period_unit.validators.append(DataRequired('A periódus léptéke nem lehet üres!'))

        if field.data == 'date':
            self.run_date.validators.append(DataRequired('Az indítás időpontja nem lehet üres!'))
            self.run_date.validators.append(GreaterThanValue(now, message='Az indítási időpontnak a jövőben kell '
                                                                          'lennie!'))

    type = SelectField(
        label='Ütemezés típusa',
        validators=[
            DataRequired('Type is required.')
        ],
        choices=Schedule.TYPES,
        default='interval'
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
        default='seconds'
    )
