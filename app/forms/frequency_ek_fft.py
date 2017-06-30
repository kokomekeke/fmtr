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
class FreqEKFFTFormFactory():
    def create_form(self, data=None):
        return FrequencyEKFFTForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class FrequencyEKFFTForm(FlaskForm):
    antenna = QuerySelectField(label='Antenna type', validators=[DataRequired('Antenna type is required.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
    frequency_f = IntegerField('Frequency', validators=[DataRequired('Frequency is required')], default=10000)
    avg_time_f = IntegerField('AVG time', validators=[DataRequired('AVG time is required.')], default=60)
    avg_mode_f = RadioField('AVG mode', validators=[DataRequired('AVG mode is required.')], choices=[
        ('AVGSUM', 'AVGSUM'), ('AVGPEAK', 'AVGPEAK')
    ], default='AVGSUM')
    dem_f = SelectField('Demodulation mode', validators=[DataRequired('Demodulation mode is required.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('LSB', 'LSB')
    ], default='AM')
    bw_f = SelectField('KF bandwidth', validators=[
        DataRequired('KF bandwidth is required.'),
        GreaterThan('span_f', message='KF bandwidth must be greater than FFT bandwidth.')
    ], choices=[
        ('150', '150'), ('300', '300'), ('600', '600'), ('1000', '1000'), ('1500', '1500'), ('2400', '2400'),
        ('2700', '2700'), ('3100', '3100'), ('4000', '4000'), ('4800', '4800'), ('6000', '6000'), ('8000', '8000')
    ], default='150')
    span_f = SelectField('FFT bandwidth', validators=[DataRequired('FFT bandwidth is required.')], choices=[
        ('1', '1'), ('2', '2'), ('5', '5'), ('10', '10'), ('20', '20'), ('50', '50'),
        ('100', '100'), ('200', '200'), ('500', '500'), ('1000', '1000'), ('2000', '2000'),
        ('5000', '5000'), ('10000', '10000')
    ], default='1')
    window_f = SelectField('FFT window function', validators=[DataRequired('FFT window function')], choices=[
        ('HANNING', 'HANNING'), ('RECTANGLE', 'RECTANGLE'), ('FLATPASS', 'FLATPASS'), ('MINIMUM', 'MINIMUM')
    ], default='HANNING')
    obw = DecimalField('Performance bandwidth', validators=[DataRequired('Performance bandwidth is required.')], default=99)

