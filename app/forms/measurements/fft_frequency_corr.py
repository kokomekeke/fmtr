from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, validators, FloatField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms.widgets import GlobalVarWidget
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.label_map import TypeLabelMap
from app.measurements.fft_frequency_corr import MeasureServiceFFTfrequencycorrection
from app.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
from app.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'fft_frequency_corr'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFFTfrequencycorrection
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FftFrequencyCorrFormFactory():

    def create_form(self, data=None):
        return FftFrequencyCorrForm(prefix=MEASUREMENT_SLUG, data=data)


class FftFrequencyCorrForm(BaseMeasureForm):
    ek_id = IntegerField(
        validators=[
            validators.optional()
        ]
    )

    frequency_f = IntegerField(
        label=labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
        default=12000
    )

    avg_time_f = IntegerField(
        label=labels.get_label('avg_time_f'),
        validators=[
            DataRequired('AVG time is required.')
        ],
        default=10
    )

    avg_mode_f = RadioField(
        labels.get_label('avg_mode_f'),
        validators=[
            DataRequired('AVG mode is required.')
        ],
        choices=[
            ('LINEAR', 'LINEAR'),
            ('MAXHOLD', 'MAXHOLD')
        ],
        default='LINEAR'
    )

    span_f = SelectField(
        labels.get_label('span_f'),
        validators=[
            DataRequired('FFT bandwidth is required.')
        ], choices=[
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
        default=2
    )

    window_f = SelectField(
        labels.get_label('window_f'),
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
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99
    )

    ek895_fft_mixer = FloatField(
        label=labels.get_label('ek895_fft_mixer'),
        default=GlobalVar.get('ek895_fft_mixer'),
        widget=GlobalVarWidget()
    )
