from wtforms import IntegerField
from wtforms import SelectField
from wtforms import  BooleanField
from wtforms.validators import DataRequired
from wtforms.validators import  Optional

from fmeter.forms.measurements.base import validate_max_limit_f
from fmeter.forms.measurements.base import validate_min_limit_f

import fmeter
from fmeter.forms.measurements.base import BaseMeasureForm
from wtforms.validators import DataRequired, NumberRange
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.duodem import MeasureServiceDuodem
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from fmeter.forms import antennas
from fmeter.forms.measurements.antenna_rotator import AntennaROTATORForm, AntennaROTATORFormFactory

MEASUREMENT_SLUG = 'duodem'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceDuodem
# TODO: recheck
labels = TypeLabelMap('duodem')


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class DuodemFormFactory():
    def create_form(self, data=None):
        print("creating duodem form")
        return DuodemForm(data=data)


class DuodemForm(BaseMeasureForm):
    # miki_id = IntegerField()
    agilent_id = IntegerField()
    rotator_id = IntegerField()
    esmb_id = IntegerField()
    interval = IntegerField(
        label=labels.get_label('interval'),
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
        label=labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    agilent_req_f = BooleanField(
        label=labels.get_label('agilent_req_f'),
        default=False)

    ch1_mod_f = SelectField(labels.get_label('ch1_mod_f'),
                            validators=[DataRequired('Input number is required.')],
                            choices=[
                                ('1', 'WFM'), ('2', 'NFM'), ('3', 'AM'), ('4', '#2')
                            ], default='AM')

    wbfm_noise_dam_f = SelectField(labels.get_label('wbfm_noise_dam_f'),
                                   validators=[DataRequired('Input number is required.')],
                                   choices=[
                                       ('1', 'ON'), ('2', 'OFF')
                                   ], default='OFF')

    nbfm_noise_dam_f = SelectField(labels.get_label('nbfm_noise_dam_f'),
                                   validators=[DataRequired('Input number is required.')],
                                   choices=[
                                       ('1', 'ON'), ('2', 'OFF')
                                   ], default='OFF')

    nbfm_vol_f = IntegerField(
        label=labels.get_label('nbfm_vol_f'),
        validators=[
            DataRequired('Volume is required.')
        ],
        default=1)

    ch2_meas_mod_f = SelectField(labels.get_label('ch2_meas_mod_f'),
                                 validators=[DataRequired('Input number is required.')],
                                 choices=[
                                     ('1', 'ON'), ('2', 'OFF')
                                 ], default='OFF')

    '''
    ch2_meas_mod_f = SelectField(labels.get_label('ch2_meas_mod_f'),
                          validators=[DataRequired('Input number is required.')],
                          choices=[
                              ('1', 'CONTINUOUS'), ('2', 'TRIGGERED')
                          ], default='TRIGGERED')
    '''
    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[DataRequired('Detector is required.')],
        choices=[
            ('PEAK', 'PEAK'),
            ('AVG', 'AVG'),
            ('FAST', 'FAST'),
            ('RMS', 'RMS')
        ], default='RMS')

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=2)  # TODO: check when dbseed is changed

    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
        default=107800000)

    dem_f = SelectField(
        labels.get_label('dem_f'),
        validators=[DataRequired('Demodulation mode is required.')],
        choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('ISB', 'ISB'),
            ('FM', 'FM')
        ], default='FM')

    bw_f = SelectField(
        labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ], choices=[

            (9000, '9000'),
            (15000, '15000'),
            (30000, '30000'),
            (100000, '100000'),
            (120000, '120000'),
            (150000, '150000'),
            (250000, '250000'),
            (300000, '300000')

        ], default=300000, coerce=int)

    divider_f = SelectField(
        labels.get_label('divider_f'),
        validators=[DataRequired('Divider mode is required.')], choices=[
            ('LOWN', 'LOW NOISE'),
            ('NORM', 'NORMAL'),
            ('LOWD', 'LOWD')
        ], default='NORMAL')

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[
            DataRequired('Measurement time is required')
        ], default=200)

    # rotator form

    set_pos_f = IntegerField(
        label=labels.get_label('set_pos_f'),
        validators=[
            # DataRequired(message='%s megadása szükséges' % labels.get_label('set_pos_f')),
            NumberRange(min=-1, max=360, message='Pozíció értéke 0 és 360 fok között kell legyen.')
        ],
        default=0)

    act_pos_f = IntegerField(
        label=labels.get_label('act_pos_f'),
        validators=[
            # DataRequired(message='%s megadása szükséges' % labels.get_label('act_pos_f')),
            # NumberRange(min=0, max=360, message='Aktuális pozíció értéke 0 és 360 fok között kell legyen.')
        ],
        default=0)

    # # Miki scelector
    # ant_addr_first_f = SelectField(
    #     labels.get_label('ant_addr_first_f'),
    #     validators=[DataRequired('Antenna1 is required.')], default='21',
    #     choices=[
    #         ('21', '21'),
    #         ('22', '22'),
    #         ('23', '23'),
    #         ('24', '24'),
    #         ('25', '25'),
    #         ('26', '26'),
    #         ('27', '27'),
    #         ('28', '28'),
    #         ('29', '29'),
    #         ('30', '30'),
    #         ('31', '31'),
    #         ('32', '32'),
    #         ('41', '41'),
    #         ('42', '42'),
    #         ('43', '43'),
    #         ('44', '44'),
    #         ('45', '45'),
    #         ('46', '46'),
    #         ('47', '47'),
    #         ('48', '48'),
    #         ('49', '49'),
    #         ('50', '50'),
    #         ('51', '51'),
    #         ('52', '52')
    #     ])
    #
    # inst_addr_first_f = SelectField(
    #     labels.get_label('inst_addr_first_f'),
    #     validators=[DataRequired('Equipment is required.')], default='0',
    #     choices=[
    #         ('0', '---'),
    #         ('1', '---'),
    #         ('2', '---'),
    #         ('3', 'ESMB'),
    #         ('4', '---'),
    #         ('5', 'HP-4402')
    #
    #     ])
    ant_addr_first_f = SelectField(
        labels.get_label('ant_addr_first_f'),
        validators=[DataRequired('Antenna is required.')],
        default='111',
        choices=[
            # 1. MUX (111-114)
            ('111', 'Antenna 1'),
            ('112', 'Antenna 2'),
            ('113', 'Antenna 3'),
            ('114', 'Antenna 4'),
            # 2. MUX (121-124)
            ('121', 'Antenna 5'),
            ('122', 'Antenna 6'),
            ('123', 'Antenna 7'),
            ('124', 'Antenna 8'),
            # 3. MUX (211-214)
            ('211', 'Antenna 9'),
            ('212', 'Antenna 10'),
            ('213', 'Antenna 11'),
            ('214', 'Antenna 12'),
            # 4. MUX (221-224)
            ('221', 'Antenna 13'),
            ('222', 'Antenna 14'),
            ('223', 'Antenna 15'),
            ('224', 'Antenna 16'),
        ]
    )

    # mid_addr_first_f → NEM kell a formban
    # automatikusan számítódik a MeasureService-ben az ANT_TO_MID_MAP alapján

    inst_addr_first_f = SelectField(
        labels.get_label('inst_addr_first_f'),
        validators=[DataRequired('Equipment is required.')],
        default='321',
        choices=[
            ('321', 'Vevő 1 (ESMB)'),
            ('322', 'Vevő 2 (HP-4402)'),
            ('323', 'Vevő 3'),
            ('324', 'Vevő 4'),
        ]
    )

    rot_req_f = BooleanField(
        label=labels.get_label('rot_req_f'),

        default=False)

    min_limit_f= IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_min_limit_f,
        ],
        default=0)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=160)

    min_limit_level = IntegerField(
        labels.get_label('min_limit_level'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_min_limit_f,
        ],
        default=-20)

    max_limit_level = IntegerField(
        labels.get_label('max_limit_level'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_max_limit_f,
        ],
        default=140)

    min_limit_itu_avg = IntegerField(
        labels.get_label('min_limit_itu_avg'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_min_limit_f,
        ],
        default=-20)

    max_limit_itu_avg = IntegerField(
        labels.get_label('max_limit_itu_avg'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_max_limit_f,
        ],
        default=20)

    min_limit_freq_offs = IntegerField(
        labels.get_label('min_limit_freq_offs'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_min_limit_f,
        ],
        default=-1000)

    max_limit_freq_offs= IntegerField(
        labels.get_label('max_limit_freq_offs'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_max_limit_f,
        ],
        default=1000)

