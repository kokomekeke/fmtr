from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, RadioField, DecimalField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.validators import *
import app
from app.measurements.frequency_ek_fft import MeasureFrequencyEKFFT

kernel = app.kernel()
measure = kernel.service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT


@kernel.service_decorator('frequency_ek_fft_form_factory')
class NardaFormFactory():
    def create_form(self, data=None):
        return FrequencyEKFFTForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class FrequencyEKFFTForm(FlaskForm):
    antenna = QuerySelectField(label='Antenna típus', validators=[DataRequired('Antenna típusának megadása kötelező.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
    frequency_f = IntegerField('Frekvencia', validators=[DataRequired('frekvencia megadása kötelező')], default=10000)
    avg_time_f = IntegerField('AVG idő', validators=[DataRequired('AVG idő megadása kötelező.')], default=60)
    avg_mode_f = RadioField('AVG mód', validators=[DataRequired('AVG mód megadása kötelező.')], choices=[
        ('AVGSUM', 'AVGSUM'), ('AVGPEAK', 'AVGPEAK')
    ], default='AVGSUM')
    dem_f = SelectField('Demodulációs mód', validators=[DataRequired('Demodulációs mód megadása kötelező.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('LSB', 'LSB')
    ], default='AM')
    bw_f = SelectField('KF Sávszélesség', validators=[
        DataRequired('KF Sávszélesség megadása kötelező.'),
        GreaterThan('span_f', message='KF Sávszélesség nagyobb kell legyen mint az FFT Sávszélesség.')
    ], choices=[
        ('150', '150'), ('300', '300'), ('600', '600'), ('1000', '1000'), ('1500', '1500'), ('2400', '2400'),
        ('2700', '2700'), ('3100', '3100'), ('4000', '4000'), ('4800', '4800'), ('6000', '6000'), ('8000', '8000')
    ], default='150')
    span_f = SelectField('FFT Sávszélesség', validators=[DataRequired('FFT Sávszélesség megadása kötelező.')], choices=[
        ('1', '1'), ('2', '2'), ('5', '5'), ('10', '10'), ('20', '20'), ('50', '50'),
        ('100', '100'), ('200', '200'), ('500', '500'), ('1000', '1000'), ('2000', '2000'),
        ('5000', '5000'), ('10000', '10000')
    ], default='1')
    window_f = SelectField('FFT Ablakfüggvény', validators=[DataRequired('FFT Ablakfüggvény megadása kötelező')], choices=[
        ('HANNING', 'HANNING'), ('RECTANGLE', 'RECTANGLE'), ('FLATPASS', 'FLATPASS'), ('MINIMUM', 'MINIMUM')
    ], default='HANNING')
    obw = DecimalField('Teljesítmény Sávszélesség', validators=[DataRequired('Teljesítmény Sávszélesség megadása kötelező.')], default=0.1)

