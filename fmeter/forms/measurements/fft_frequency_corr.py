from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, validators, FloatField, \
    HiddenField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, Optional

import fmeter
from fmeter.forms.validators import GreaterThan
from fmeter.forms.widgets import GlobalVarWidget
from fmeter.forms import antennas
from fmeter.forms.measurements.base import BaseMeasureForm, validate_max_limit_f
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.fft_frequency_corr import MeasureServiceFFTfrequencycorrection
from fmeter.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
from fmeter.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'fft_frequency_corr'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFFTfrequencycorrection
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FftFrequencyCorrFormFactory():

    def create_form(self, data=None):
        return FftFrequencyCorrForm(prefix=MEASUREMENT_SLUG, data=data)


class FftFrequencyCorrForm(BaseMeasureForm):
    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required this is main')
        ],
        default=12000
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
        label=labels.get_label('window_f'),
        validators=[
            DataRequired('FFT window function')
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
        label=labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99
    )

    delay_time = StringField(
        labels.get_label('delay_time'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=10
    )

    # ek895_fft_mixer = FloatField(
    ek895_fft_mixer = StringField(
        label=labels.get_label('ek895_fft_mixer'),
        default=GlobalVar.get('ek895_fft_mixer'),
        widget=GlobalVarWidget(),
        validators=[
            # validators.length(max=100)
        ]
    )

    dem_f = SelectField(
        label=labels.get_label('dem_f'),
        validators=[
            DataRequired('Demodulation mode is required.')
        ], choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('LSB', 'LSB')
        ], default='AM')

    bw_f = SelectField(
        label=labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ],
        choices=[
            (1, '150'),
            (3, '300'),
            (6, '600'),
            (10, '1000'),
            (15, '1500'),
            (24, '2400'),
            (27, '2700'),
            (31, '3100'),
            (40, '4000'),
            (48, '4800'),
            (60, '6000'),
            (80, '8000'),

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

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[DataRequired('Measurement time is required')], default=200)

    receiver_frequency_f = IntegerField(
        labels.get_label('receiver_frequency_f'),
        validators=[
            DataRequired('Receiver frequency is required')
        ],
        default=540000
    )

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
