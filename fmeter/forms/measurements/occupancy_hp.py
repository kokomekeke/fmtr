from wtforms import IntegerField
from wtforms import SelectField
from wtforms import FloatField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange, Optional

import fmeter
from fmeter.forms import antennas
from fmeter.forms.measurements.base import BaseMeasureForm, validate_max_limit_f
from fmeter.forms.measurements.base import validate_min_limit_f
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.occupancy_hp import MeasureServiceOccupancyHP

MEASUREMENT_SLUG = 'occupancy_hp'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceOccupancyHP
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class OccupancyHPFormFactory():
    def create_form(self, data=None):
        print("creating occupancy hp form")
        return OccupancyHPForm(data=data)


class OccupancyHPForm(BaseMeasureForm):
    print("occupancy hp form")
    start_f = IntegerField(
        labels.get_label('start_f'),
        validators=[
            DataRequired('Start is required.'),
            NumberRange(min=10000, max=30000000, message='Start frequency must be between 10kHz and 30MHz.')
        ],
        default=800000)

    stop_f = IntegerField(
        labels.get_label('stop_f'),
        validators=[
            DataRequired('Stop frequency is required.'),
            NumberRange(min=10000, max=30000000, message='Stop frequency must be between 10kHz and 30MHz.'),
            GreaterThan('start_f', message='Stop frequency bust be larger than Start frequency.')
        ],
        default=1000000)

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

    no_val_f = IntegerField(
        labels.get_label('no_val_f'),
        validators=[
            DataRequired('Number of values is required'),
            NumberRange(min=401, max=401, message='Number of values must be between 401 and 401'),
        ],
        default=401)

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.'
            )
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
        validators=[
            DataRequired('Trace mode is required.')
        ],
        choices=[
            ('MH', 'Max Hold'),
            ('CW', 'Clear Write')
        ],
        default='CW')

    rbw_vbw_f = SelectField(
        labels.get_label('rbw_vbw_f'),
        validators=[
            DataRequired('VBW/RBW rate is required.')
        ],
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
        validators=[
            DataRequired('Reference level is required.')
        ],
        choices=[
            ('-40', '67'),
            ('-30', '77'),
            ('-20', '87'),
            ('-10', '97'),
            ('0', '107'),
            ('10', '117'),
            ('20', '127') #TODO:there is a 107 difference it should be continous 67 - 127
        ],
        default='97')

    inp_att_f = SelectField(
        labels.get_label('inp_att_f'),
        validators=[
            DataRequired('Input damping is required.')
        ],
        choices=[
            ('-1 (AUTO)', '-1 (AUTO)'),
            ('0', '0'),
            ('10', '10'),
            ('20', '20'),
            ('30', '30'),
            ('40', '40')
        ],
        default='-1 (AUTO)')

    inp_att_f_sent = FloatField(
        labels.get_label('no_val_f'),
        validators=[],
        default=0)

    ref_level_f_sent = FloatField(
        labels.get_label('no_val_f'),
        validators=[],
        default=0)

    avg_f = SelectField(
        labels.get_label('avg_f'),
        validators=[
            DataRequired('AVG numer is required.')
        ],
        default=4,
        choices=[
            ('4', '4'),
            ('8', '8'),
            ('16', '16'),
            ('32', '32'),
            ('64', '64'),
            ('128', '128'),
            ('256', '256')
        ])

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_min_limit_f,
        ],
        default=-20)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=140)
