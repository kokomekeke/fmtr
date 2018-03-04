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
from app.measurements.esmb_fft_frequency_corr import MeasureServiceESMBFFTfrequencycorrection

MEASUREMENT_SLUG = 'esmb_fft_frequency_corr'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceESMBFFTfrequencycorrection
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFFTCorrFormFactory():
    def create_form(self, data=None):
        print("esmb fft form creating")
        return FieldStrengthESMBFFTCorrForm(data=data)


class FieldStrengthESMBFFTCorrForm(BaseMeasureForm):
    print("esmb fft form")


    esmb_id = IntegerField()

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

    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[
            DataRequired('Detector is required.')
        ],
        default='RMS',
        choices=[
            ('OFF', 'OFF'),
            ('RMS', 'RMS'),
            ('PLUS_PEAK', 'PLUS_PEAK'),
            ('MINUS_PEAK', 'MINUS_PEAK')
        ])

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            # GreaterThan('period', allow_equal=True, message='Measurement length must be greater or equal to Sampling period.')
        ],
        default=10)

    period = StringField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default='1')

    dem_f = SelectField(
        labels.get_label('dem_f'),
        validators=[
            DataRequired('Demodulation mode is required.')
        ],
        choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('ISB', 'ISB'),
            ('LSB', 'LSB')
        ],
        default='AM')

    bw_f = SelectField(
        labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ],
        choices=[
            (150, '150'),
            (1500, '1500'),
            (2500, '2500'),
            (3000, '3000'),
            (4000, '4000'),
            (6000, '6000'),
            (8000, '8000'),
            (9000, '9000')
        ],
        default=9000,
        coerce=int)

    divider_f = SelectField(
        labels.get_label('divider_f'),
        validators=[
            DataRequired('Divider mode is required.')
        ],
        choices=[
            ('LOW NOISE', 'LOW NOISE'),
            ('NORMAL', 'NORMAL'),
            ('LOW DISTORSION', 'LOW DISTORSION')
        ],
        default='NORMAL')

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[
            DataRequired('Measurement time is required')
        ],
        default=200)