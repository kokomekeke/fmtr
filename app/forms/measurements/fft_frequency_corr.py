from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, RadioField, DecimalField, BooleanField,StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.frequency_ek_fft import MeasureFrequencyEKFFT
from datetime import datetime
kernel = app.kernel()
measure = kernel.service('frequency_ek_fft')  # type: MeasureFrequencyEKFFT
labels = TypeLabelMap('frequency_ek_fft')


@kernel.service_decorator('frequency_ek_fft_form_factory')
class FreqEKFFTFormFactory():
    def create_form(self, data=None):
        print("creating ek fft form")
        return FrequencyEKFFTForm(data=data)


def antennas():
    print("ek fft antennas")
    # return measure.equipment_db.antennas.all()
    return measure.equipment_db.antennas


class FrequencyEKFFTForm(BaseMeasureForm):
    print("ek fft form")
    antenna = QuerySelectField(label=labels.get_label('antenna'), validators=[DataRequired('Antenna type is required.')],
                               query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
    frequency_f = IntegerField(labels.get_label('frequency_f'), validators=[DataRequired('Frequency is required')], default=75000)
    avg_time_f = IntegerField(labels.get_label('avg_time_f'), validators=[DataRequired('AVG time is required.')], default=60)
    avg_mode_f = RadioField(labels.get_label('avg_mode_f'), validators=[DataRequired('AVG mode is required.')], choices=[
        ('LINEAR', 'LINEAR'), ('MAXHOLD', 'MAXHOLD')
    ], default='LINEAR')
    span_f = SelectField(labels.get_label('span_f'), validators=[DataRequired('FFT bandwidth is required.')], choices=[
        (1, '1'), (2, '2'), (5, '5'), (10, '10'), (20, '20'), (50, '50'),
        (100, '100'), (200, '200'), (500, '500'), (1000, '1000'), (2000, '2000'),
        (5000, '5000'), (10000, '10000')
    ], coerce=int, default=500)
    window_f = SelectField(labels.get_label('window_f'), validators=[DataRequired('FFT window function')], choices=[
        ('HANNING', 'HANNING'), ('RECT', 'RECT'), ('FLATPASS', 'FLATPASS'), ('MINIMUM', 'MINIMUM')
    ], default='HANNING')
    obw = DecimalField(labels.get_label('obw'), validators=[DataRequired('Performance bandwidth is required.')], default=99)
    name = StringField(labels.get_label('name'), default="FFTkorrekció"+datetime.now().strftime("%Y%m%d"))
