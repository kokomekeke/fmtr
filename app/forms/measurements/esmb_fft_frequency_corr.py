from datetime import datetime

from wtforms import IntegerField
from wtforms import SelectField
from wtforms import RadioField
from wtforms import DecimalField
from wtforms import StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas, mixers
from app.forms.measurements.base import BaseMeasureForm
from app.label_map import TypeLabelMap
from app.measurements.esmb_fft_frequency_corr import MeasureESMBFFTfrequencycorrection

MEASUREMENT_SLUG = 'esmb_fft_frequency_corr'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureESMBFFTfrequencycorrection
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFFTCorrFormFactory():
    def create_form(self, data=None):
        print("esmb fft form creating")
        return FieldStrengthESMBFFTCorrForm(data=data)


class FieldStrengthESMBFFTCorrForm(BaseMeasureForm):
    print("esmb fft form")
    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[DataRequired('Antenna type is required.')
                    ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)
    mixer_factor = QuerySelectField(
        label=labels.get_label('mixer_factor'),
        validators=[
            DataRequired('Mixer value required.')
        ],
        query_factory=mixers(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1
    )
    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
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
    name = StringField(
        labels.get_label('name'),
        default="" + datetime.now().strftime("%Y%m%d")
    )
    sweep_time = IntegerField(
        labels.get_label('sweep_time'),
        default=100)
