from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, RadioField, DecimalField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.validators import *
import app
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT

kernel = app.kernel()
measure = kernel.service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT


@kernel.service_decorator('field_strength_esmb_fft_form_factory')
class NardaFormFactory():
    def create_form(self, data=None):
        return FieldStrengthESMBFFTForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class FieldStrengthESMBFFTForm(FlaskForm):
    antenna = QuerySelectField(label='Antenna típus', validators=[DataRequired('Antenna típusának megadása kötelező.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
    frequency_f = IntegerField('Frekvencia', validators=[DataRequired('frekvencia megadása kötelező')], default=75000)
    avg_time_f = IntegerField('AVG idő', validators=[DataRequired('AVG idő megadása kötelező.')], default=60)
    avg_mode_f = RadioField('AVG mód', validators=[DataRequired('AVG mód megadása kötelező.')], choices=[
        ('LINEAR', 'LINEAR'), ('MAXHOLD', 'MAXHOLD')
    ], default='LINEAR')
    dem_f = SelectField('Demodulációs mód', validators=[DataRequired('Demodulációs mód megadása kötelező.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('ISB', 'ISB'), ('LSB', 'LSB')
    ], default='AM')
    bw_f = SelectField('KF Sávszélesség', validators=[
        DataRequired('KF Sávszélesség megadása kötelező.'),
        GreaterThan('span_f', message='KF Sávszélesség nagyobb kell legyen mint az FFT Sávszélesség.')
    ], choices=[
        ('150', '150'), ('1500', '1500'), ('2500', '2500'), ('3000', '3000'), ('4000', '4000'), ('6000', '6000'),
        ('8000', '8000'), ('9000', '9000'), ('15000', '15000'), ('30000', '30000'), ('100000', '100000'),
        ('120000', '120000'), ('150000', '150000'), ('250000', '250000'), ('300000', '300000')
    ], default='1500')
    divider_f = SelectField('Osztó mód', validators=[DataRequired('Osztó mód megadása kötelező.')], choices=[
        ('LOW NOISE', 'LOW NOISE'), ('NORMAL', 'NORMAL'), ('LOW DISTORSION', 'LOW DISTORSION')
    ], default='NORMAL')
    span_f = SelectField('FFT Sávszélesség', validators=[DataRequired('FFT Sávszélesség megadása kötelező.')], choices=[
        ('1', '1'), ('2', '2'), ('5', '5'), ('10', '10'), ('20', '20'), ('50', '50'),
        ('100', '100'), ('200', '200'), ('500', '500'), ('1000', '1000'), ('2000', '2000'),
        ('5000', '5000'), ('10000', '10000')
    ], default='500')
    window_f = SelectField('FFT Ablakfüggvény', validators=[DataRequired('FFT Ablakfüggvény megadása kötelező')], choices=[
        ('HANNING', 'HANNING'), ('RECTANGLE', 'RECTANGLE'), ('FLATPASS', 'FLATPASS'), ('MINIMUM', 'MINIMUM')
    ], default='HANNING')
    obw = DecimalField('Teljesítmény Sávszélesség', validators=[DataRequired('Teljesítmény Sávszélesség megadása kötelező.')], default=0.1)

