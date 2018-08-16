from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, BooleanField, StringField, validators
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange

from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.field_strength_hp import MeasureServiceFieldStrengthHP
from datetime import datetime
from app.models import Antenna

MEASUREMENT_SLUG = 'field_strength_hp'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceFieldStrengthHP
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class FieldStrengthHPFormFactory():
    def create_form(self, data=None):
        print("creating hp field strength form")
        return FieldStrengthHPForm(data=data)


class FieldStrengthHPForm(BaseMeasureForm):
    print("hp field strength form")
    center_f = IntegerField(
        labels.get_label('center_f'),
        validators=[
            DataRequired('Center frequency is required.'),
            NumberRange(min=10000, max=30000000, message='Center frequency must be between 10kHz and 30MHz.')
        ],
        default=873000)

    rbw_f = SelectField(
        labels.get_label('rbw_f'),
        validators=[
            DataRequired('RBW is required.')
        ],
        default=1000,
        choices=[
            ('1000', '1 kHz'),
            ('3000', '3 kHz'),
            ('10000', '10 kHz'),
            ('30000', '30 kHz'),
            ('100000', '100 kHz'),
            ('300000', '300 kHz'),
            ('1000000', '1 MHz'),
            ('3000000', '3 MHz')
        ])

    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[
            DataRequired('Detector is required.')
        ],
        default='SAMPLE',
        choices=[
            ('SAMPLE', 'SAMPLE'),
            ('AVG', 'AVG')
        ])

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurement length must be greater or equal to Sampling period.')
        ],
        default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)

    tracemode_f = SelectField(
        labels.get_label('tracemode_f'),
        validators=[DataRequired('Trace mode is required.')],
        choices=[
            ('MH', 'Max Hold'),
            ('CW', 'Clear Write')
        ],
        default='CW')

    rbw_vbw_f = SelectField(
        labels.get_label('rbw_vbw_f'),
        validators=[DataRequired('VBW/RBW rate is required.')],
        choices=[
            ('-1', 'AUTO'),
            ('0.1', '0.1'),
            ('0.3', '0.3'),
            ('1', '1'),
            ('3', '3'),
            ('10', '10')
        ],
        default='3')

    ref_level_f = SelectField(
        labels.get_label('ref_level_f'),
        validators=[DataRequired('Reference level is required.')], choices=[
            ('-20', '87'),
            ('-10', '97'),
            ('0', '107'),
            ('10', '117'),
            ('0', '127')
        ],
        default='-10')

    inp_att_f = SelectField(
        labels.get_label('inp_att_f'),
        validators=[DataRequired('Input damping is required.')], choices=[
            ('-1', '(AUTO)'),
            ('0', '0'),
            ('10', '10'),
            ('20', '20'),
            ('30', '30'),
            ('40', '40')
        ],
        default='0')

    no_val_f = IntegerField(
        labels.get_label('no_val_f'), validators=[
            DataRequired('Pontok számának megadása kötelező'),
            NumberRange(min=1, message='Legalább 1 adatpont szükséges.'),
        ],
        default=401)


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
