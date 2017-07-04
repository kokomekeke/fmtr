from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, RadioField, DecimalField, BooleanField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT

kernel = app.kernel()
measure = kernel.service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
labels = TypeLabelMap('field_strength_esmb_fft')


@kernel.service_decorator('field_strength_esmb_fft_form_factory')
class FieldStrengthESMBFFTFormFactory():
    def create_form(self, data=None):
        return FieldStrengthESMBFFTForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class FieldStrengthESMBFFTForm(FlaskForm):
    antenna = QuerySelectField(label=labels.getLabel('antenna'), validators=[DataRequired('Antenna type is required.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)
    frequency_f = IntegerField(labels.getLabel('frequency_f'), validators=[DataRequired('Frequency is required')], default=75000)
    avg_time_f = IntegerField(labels.getLabel('avg_time_f'), validators=[DataRequired('AVG time is required.')], default=60)
    avg_mode_f = RadioField(labels.getLabel('avg_mode_f'), validators=[DataRequired('AVG mode is required.')], choices=[
        ('LINEAR', 'LINEAR'), ('MAXHOLD', 'MAXHOLD')
    ], default='LINEAR')
    dem_f = SelectField(labels.getLabel('dem_f'), validators=[DataRequired('Demodulation mode is required.')], choices=[
        ('AM', 'AM'), ('CW', 'CW'), ('USB', 'USB'), ('ISB', 'ISB'), ('LSB', 'LSB')
    ], default='AM')
    bw_f = SelectField(labels.getLabel('bw_f'), validators=[
        DataRequired('KF bandwidth is required.'),
        GreaterThan('span_f', message='KF bandwidth must be greater than FFT bandwidth.')
    ], coerce=int, choices=[
        (150, '150'), (1500, '1500'), (2500, '2500'), (3000, '3000'), (4000, '4000'), (6000, '6000'),
        (8000, '8000'), (9000, '9000'), (15000, '15000'), (30000, '30000'), (100000, '100000'),
        (120000, '120000'), (150000, '150000'), (250000, '250000'), (300000, '300000')
    ], default=1500)
    divider_f = SelectField(labels.getLabel('divider_f'), validators=[DataRequired('Divider mode.')], choices=[
        ('LOW NOISE', 'LOW NOISE'), ('NORMAL', 'NORMAL'), ('LOW DISTORSION', 'LOW DISTORSION')
    ], default='NORMAL')
    span_f = SelectField(labels.getLabel('span_f'), validators=[DataRequired('FFT bandwidth is required.')], choices=[
        (1, '1'), (2, '2'), (5, '5'), (10, '10'), (20, '20'), (50, '50'),
        (100, '100'), (200, '200'), (500, '500'), (1000, '1000'), (2000, '2000'),
        (5000, '5000'), (10000, '10000')
    ], coerce=int, default=500)
    window_f = SelectField(labels.getLabel('window_f'), validators=[DataRequired('FFT window function is required')], choices=[
        ('HANNING', 'HANNING'), ('RECT', 'RECT'), ('FLATPASS', 'FLATPASS'), ('MINIMUM', 'MINIMUM')
    ], default='HANNING')
    obw = DecimalField(labels.getLabel('obw'), validators=[DataRequired('Performance bandwidth is required.')], default=99)

    auto_export = BooleanField(labels.getLabel('auto_export'), default=False)