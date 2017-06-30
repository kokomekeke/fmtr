from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.validators import *
import app
from app.measurements.field_strength_esmb import MeasureFieldStrengthESMB

kernel = app.kernel()
measure = kernel.service('field_strength_esmb')  # type: MeasureFieldStrengthESMB


@kernel.service_decorator('field_strength_esmb_form_factory')
class FieldStrengthESMBFormFactory():
    def create_form(self, data=None):
        return FieldStrengthESMBForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class FieldStrengthESMBForm(FlaskForm):
    det_f = SelectField('Detector', validators=[DataRequired('Detector is required.')], default='SAMPLE', choices=[
        ('PEAK', 'PEAK'), ('AVG', 'AVG'), ('FAST', 'FAST'), ('RMS', 'RMS')
    ])

    interval = IntegerField('Measurement length', validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField('Sampling period', validators=[DataRequired('Sampling period is required.')], default=1)

    antenna = QuerySelectField(label='Antenna type', validators=[DataRequired('Antenna type is required.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    frequency_f = IntegerField('Frequency', validators=[DataRequired('Frequency is required')], default=10000)

    dem_f = SelectField('Demodulation mode', validators=[DataRequired('Demodulation mode is required.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('ISB', 'ISB'), ('LSB', 'LSB')
    ], default='AM')

    bw_f = SelectField('KF bandwidth', validators=[DataRequired('KF bandwidth is required.')], choices=[
        ('150', '150'), ('1500', '1500'), ('2500', '2500'), ('3000', '3000'), ('4000', '4000'), ('6000', '6000'),
        ('8000', '8000'), ('9000', '9000')
    ], default='150')

    divider_f = SelectField('Divider mode', validators=[DataRequired('Divider mode is required.')], choices=[
        ('LOW NOISE', 'LOW NOISE'), ('NORMAL', 'NORMAL'), ('LOW DISTORSION', 'LOW DISTORSION')
    ], default='NORMAL')

    meas_time_f = IntegerField('Measurement time', validators=[DataRequired('Measurement time is required')], default=200)
