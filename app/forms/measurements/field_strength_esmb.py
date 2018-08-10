from wtforms import IntegerField
from wtforms import SelectField
from app.forms.extensions import IntegerFieldWithDefault
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.field_strength_esmb import MeasureServiceFieldStrengthESMB

MEASUREMENT_SLUG = 'field_strength_esmb'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthESMB
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthESMBFormFactory():
    def create_form(self, data=None):
        print("creating esmb form")
        return FieldStrengthESMBForm(prefix=MEASUREMENT_SLUG, data=data)


class FieldStrengthESMBForm(BaseMeasureForm):
    print("create only esmb form")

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

    interval = IntegerField(
        labels.get_label('interval'), validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.')
        ], default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[DataRequired('Antenna type is required.')],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    frequency_f = IntegerFieldWithDefault(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('ESMB Frequency is required')
        ])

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
            DataRequired('Measurement min limit is required')
        ],
        default=40)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            DataRequired('Measurement max limit is required'),
            GreaterThan('min_limit_f', message='Max limit must be larger than Start frequency.')
        ],
        default=140)
