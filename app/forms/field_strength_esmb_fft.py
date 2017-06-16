from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.validators import *
import app
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT

measure = app.kernel().service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT


def antennas():
    return measure.equipment_db.antennas.all()


class FieldStrengthESMBFFTForm(FlaskForm):
    det_f = SelectField('Detektor', validators=[DataRequired('Detektor megadása kötelező.')], default='SAMPLE', choices=[
        ('PEAK', 'PEAK'), ('AVG', 'AVG'), ('FAST', 'FAST'), ('RMS', 'RMS')
    ])

    interval = IntegerField('Mérés időtartama (mp)', validators=[
        DataRequired('Mérés időtartamának megadása kötelező.'),
        GreaterThan('period', allow_equal=True, message='Mérés időtartama nagyobb vagy egyenlő kell legyen mint a mintavételi periódus.')
    ], default=10)

    period = IntegerField('Mintavételi periódus (mp)', validators=[DataRequired('Mintavételi periódus megadása kötelező.')], default=1)

    antenna = QuerySelectField(label='Antenna típus', validators=[DataRequired('Antenna típusának megadása kötelező.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    frequency_f = IntegerField('Frekvencia (Hz)', validators=[DataRequired('frekvencia megadása kötelező')], default=10000)

    dem_f = SelectField('Demodulációs mód', validators=[DataRequired('Demodulációs mód megadása kötelező.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('ISB', 'ISB'), ('LSB', 'LSB')
    ], default='AM')

    bw_f = SelectField('KF Sávszélesség', validators=[DataRequired('KF Sávszélesség megadása kötelező.')], choices=[
        ('150', '150'), ('1500', '1500'), ('2500', '2500'), ('3000', '3000'), ('4000', '4000'), ('6000', '6000'),
        ('8000', '8000'), ('9000', '9000')
    ], default='150')

    divider_f = SelectField('Osztó mód', validators=[DataRequired('Osztó mód megadása kötelező.')], choices=[
        ('LOW NOISE', 'LOW NOISE'), ('NORMAL', 'NORMAL'), ('LOW DISTORSION', 'LOW DISTORSION')
    ], default='NORMAL')

    meas_time_f = IntegerField('Mérési Idő', validators=[DataRequired('Mérési idő megadása kötelező.')], default=200)
