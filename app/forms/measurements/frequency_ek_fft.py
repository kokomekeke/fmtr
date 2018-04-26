from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, validators, FloatField, TextField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms.widgets import GlobalVarWidget
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.label_map import TypeLabelMap
from app.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
from app.models import Antenna, GlobalVar

MEASUREMENT_SLUG = 'frequency_ek_fft'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFrequencyEKFFT
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FreqEKFFTFormFactory():
    def create_form(self, data=None):
        return FrequencyEKFFTForm(prefix=MEASUREMENT_SLUG, data=data)


class FrequencyEKFFTForm(BaseMeasureForm):
    ek_id = IntegerField(
        validators=[
            validators.optional()
        ]
    )

    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
        default=12000
    )

    avg_time_f = IntegerField(
        labels.get_label('avg_time_f'),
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
        default=20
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
