from datetime import datetime
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, Field
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

from app.forms import antennas, mixers
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT
from app.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'field_strength_esmb_fft'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureFieldStrengthESMBFFT
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFFTFormFactory():
    def create_form(self, data=None):
        print("esmb fft form creating")
        return FieldStrengthESMBFFTForm(data=data)


class FieldStrengthESMBFFTForm(BaseMeasureForm):
    print("esmb fft form")

    esmb_id = IntegerField()

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    mixer_factor = QuerySelectField(
        label=labels.get_label('mixer_factor'),
        validators=[DataRequired('Mixer value required.')],
        query_factory=mixers(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    # mixer_factor = IntegerField(labels.get_label('mixer_factor'), validators=[DataRequired('Factor is required')], default=10)

    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[DataRequired('Frequency is required')],
        default=75000)

    avg_time_f = IntegerField(
        labels.get_label('avg_time_f'),
        validators=[
            DataRequired('AVG time is required.')
        ],
        default=60)

    avg_mode_f = RadioField(
        labels.get_label('avg_mode_f'),
        validators=[
            DataRequired('AVG mode is required.')
        ],
        choices=[
            ('LINEAR', 'LINEAR'),
            ('MAXHOLD', 'MAXHOLD')
        ],
        default='LINEAR')

    span_f = SelectField(
        labels.get_label('span_f'),
        validators=[
            DataRequired('FFT bandwidth is required.')
        ],
        choices=[
            (1, '1'),
            (2, '2'),
            (5, '5'),
            (10, '10'),
            (20, '20'),
            (50, '50'),
            (100, '100'),
            (200, '200'),
            (500, '500'),
            (1000, '1000'),
            (2000, '2000'),
            (5000, '5000'),
            (10000, '10000')
        ],
        coerce=int,
        default=200)

    window_f = SelectField(
        labels.get_label('window_f'),
        validators=[
            DataRequired('FFT window function is required')
        ],
        choices=[
            ('HANNING', 'HANNING'),
            ('RECT', 'RECT'),
            ('FLATPASS', 'FLATPASS'),
            ('MINIMUM', 'MINIMUM')
        ],
        default='HANNING')

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99)

    delay_time = StringField(
        labels.get_label('delay_time'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=10)

    remain_time = IntegerField(labels.get_label('remain_time'), default=0)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    interval = IntegerField(
        label=labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.'
            )
        ],
        default=10)
