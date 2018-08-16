from datetime import datetime
from wtforms import IntegerField
from wtforms import SelectField
from wtforms import StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.extensions import IntegerFieldWithDefault
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.field_strength_ek import MeasureServiceFieldStrengthEK
from app.models import Antenna
from app.forms import antennas

MEASUREMENT_SLUG = 'field_strength_ek'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()

measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthEK
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthEKFormFactory():
    def create_form(self, data=None):
        print("creating field strength ek form factory")
        return FieldStrengthEKForm(data=data)


class FieldStrengthEKForm(BaseMeasureForm):
    print("field strength ek measure form")
    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True,
                    message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(
        label=labels.get_label('period'),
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
        default=Antenna.no_input_antenna())

    frequency_f = IntegerFieldWithDefault(
        label=labels.get_label('frequency_f'),
        validators=[DataRequired('Frequency is required EK')],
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

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[DataRequired('Measurement time is required')], default=200)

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