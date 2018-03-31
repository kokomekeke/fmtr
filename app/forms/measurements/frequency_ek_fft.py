from datetime import datetime
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.forms.widgets import GlobalVarWidget
from app.label_map import TypeLabelMap
from app.measurements.frequency_ek_fft import MeasureServiceFrequencyEKFFT
from app.models import Antenna, GlobalVar

kernel = app.kernel()
measure = kernel.service('frequency_ek_fft')  # type: MeasureServiceFrequencyEKFFT
labels = TypeLabelMap('frequency_ek_fft')


@kernel.service_decorator('frequency_ek_fft_form_factory')
class FreqEKFFTFormFactory():
    def create_form(self, data=None):
        print("creating ek fft form")
        return FrequencyEKFFTForm(data=data)


def antennas():
    sess = kernel.service("db").session
    antennak = sess.query(Antenna).filter(Antenna.equipments.any(slug=measure.equipment_db.slug)).all()
    return antennak


class FrequencyEKFFTForm(BaseMeasureForm):
    print("ek fft form")

    ek_id = IntegerField()

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas,
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
        default=12000)

    avg_time_f = IntegerField(
        labels.get_label('avg_time_f'),
        validators=[
            DataRequired('AVG time is required.')
        ],
        default=10)

    avg_mode_f = RadioField(
        labels.get_label('avg_mode_f'),
        validators=[
            DataRequired('AVG mode is required.')
        ],
        choices=[
            ('LINEAR', 'LINEAR'),
            ('MAXHOLD', 'MAXHOLD')
        ], default='LINEAR')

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
            DataRequired('FFT window function')
        ],
        choices=[
            ('HANNING', 'HANNING'),
            ('RECT', 'RECT'),
            ('FLATPASS', 'FLATPASS'),
            ('MINIMUM', 'MINIMUM')
        ], default='HANNING')

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99)

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            # GreaterThan('period', allow_equal=True, message='Measurement length must be greater or equal to Sampling period.')
        ],
        default=10)

    delay_time = StringField(
        labels.get_label('delay_time'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=10)

    ek_freq_error = StringField(
        label=labels.get_label('ek895_fft_freq_error'),
        default=GlobalVar.get('ek895_fft_freq_error'),
        widget=GlobalVarWidget()
    )
