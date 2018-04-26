from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField, validators, FloatField
from wtforms.validators import DataRequired

import app
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.forms.widgets import GlobalVarWidget
from app.label_map import TypeLabelMap
from app.measurements.field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT
from app.models import GlobalVar

MEASUREMENT_SLUG = 'field_strength_esmb_fft'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthESMBFFT
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFFTFormFactory():
    def create_form(self, data=None):
        return FieldStrengthESMBFFTForm(prefix=MEASUREMENT_SLUG, data=data)


class FieldStrengthESMBFFTForm(BaseMeasureForm):
    esmb_id = IntegerField(
        validators=[
            validators.optional()
        ]
    )

    # mixer_factor = IntegerField(labels.get_label('mixer_factor'), validators=[DataRequired('Factor is required')], default=10)

    frequency_f = IntegerField(
        label=labels.get_label('frequency_f'),
        validators=[DataRequired('Frequency is required')],
        default=75000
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
