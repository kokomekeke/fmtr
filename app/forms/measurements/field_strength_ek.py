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

kernel = app.kernel()
measure = kernel.service('field_strength_ek')  # type: MeasureServiceFieldStrengthEK
labels = TypeLabelMap('field_strength_ek')


@kernel.service_decorator('field_strength_ek_form_factory')
class FieldStrengthEKFormFactory():
    def create_form(self, data=None):
        print("creating field strength ek form factory")
        return FieldStrengthEKForm(data=data)


def antennas():
    sess = kernel.service("db").session
    antennak = sess.query(Antenna).filter(Antenna.equipments.any(slug=measure.equipment_db.slug)).all()
    return antennak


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
        query_factory=antennas,
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    frequency_f = IntegerFieldWithDefault(
        label=labels.get_label('frequency_f'),
        validators=[DataRequired('Frequency is required')],
        )

    dem_f = SelectField(
        label=labels.get_label('dem_f'),
        validators=[
            DataRequired('Demodulation mode is required.')
        ], choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('ISB', 'ISB'),
            ('LSB', 'LSB')
        ], default='AM')

    bw_f = SelectField(
        label=labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ],
        choices=[
            (150, '150'),
            (300, '300'),
            (600, '600'),
            (1000, '1000'),
            (1500, '1500'),
            (2400, '2400'),
            (2700, '2700'),
            (3100, '3100'),
            (4000, '4000'),
            (4800, '4800'),
            (6000, '6000'),
            (8000, '8000'),
            (9000, '9000'),

        ],
        default=8000,
        coerce=int)

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[DataRequired('Measurement time is required')], default=200)
