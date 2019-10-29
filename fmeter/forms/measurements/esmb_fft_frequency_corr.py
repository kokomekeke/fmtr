from datetime import datetime

from wtforms import IntegerField, validators, FloatField, HiddenField
from wtforms import SelectField
from wtforms import RadioField
from wtforms import DecimalField
from wtforms import StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, Optional

import fmeter
from fmeter.forms.validators import GreaterThan
from fmeter.forms.widgets import GlobalVarWidget
from fmeter.forms import antennas, mixers
from fmeter.forms.measurements.base import BaseMeasureForm, validate_max_limit_f
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.esmb_fft_frequency_corr import MeasureServiceESMBFFTfrequencycorrection
from fmeter.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'esmb_fft_frequency_corr'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceESMBFFTfrequencycorrection
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFFTCorrFormFactory():
    def create_form(self, data=None):
        return FieldStrengthESMBFFTCorrForm(prefix=MEASUREMENT_SLUG, data=data)


class FieldStrengthESMBFFTCorrForm(BaseMeasureForm):
    # mixer_factor = IntegerField(labels.get_label('mixer_factor'), validators=[DataRequired('Factor is required')], default=10)

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[DataRequired('Antenna type is required.')],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    frequency_f = IntegerField(
        label=labels.get_label('frequency_f'),
        validators=[DataRequired('FFT frequency is required')],
        default=75000
    )

    avg_no_f = IntegerField(
        labels.get_label('avg_no_f'),
        validators=[
            DataRequired('AVG number is required.')
        ],
        default=10
    )

    avg_mode_f = RadioField(
        labels.get_label('avg_mode_f'),
        validators=[
            DataRequired('AVG mode is required.')
        ],
        choices=[
            ('SUM', 'SUM'),
            ('EXP', 'EXP')
        ],
        default='SUM'
    )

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
        default=200
    )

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
        default='HANNING'
    )

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99
    )

    esmb_fft_mixer = FloatField(
        label=labels.get_label('esmb_fft_mixer'),
        default=GlobalVar.get('esmb_fft_mixer'),
        widget=GlobalVarWidget()
    )

    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[DataRequired('Detector is required.')],
        choices=[
            ('POS', 'PEAK'),
            ('PAV', 'AVG'),
            ('FAST', 'FAST'),
            ('RMS', 'RMS')
        ],
        default='PAV')

    receiver_frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Receiver frequency is required')
        ],
        default=540000)

    dem_f = SelectField(
        labels.get_label('dem_f'),
        validators=[DataRequired('Demodulation mode is required.')],
        choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('ISB', 'ISB'),
            ('LSB', 'LSB')
        ], default='AM')

    bw_f = SelectField(
        labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ], choices=[
            (150, '150'),
            (300, '300'),
            (600, '600'),
            (1000, '1000'),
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

    ch_selector_f = SelectField(
        label=labels.get_label('ch_selector_f'),
        validators=[
            DataRequired('CH select is required.')
        ],
        choices=[
            ('A', 'A'),
            ('B', 'B'),

        ],
        default='A')

    divider_f = SelectField(
        labels.get_label('divider_f'),
        validators=[DataRequired('Divider mode is required.')], choices=[
            ('LOW NOISE', 'LOW NOISE'),
            ('NORMAL', 'NORMAL'),
            ('LOW DISTORSION', 'LOW DISTORSION')
        ], default='NORMAL')

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[
            DataRequired('Measurement time is required')
        ],
        default=200)

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
        ],
        default=-20)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=140)

    interval = HiddenField(
        labels.get_label('interval'), validators=[

        ], default=0)