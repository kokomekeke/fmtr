from wtforms import IntegerField
from wtforms import SelectField
from wtforms import  BooleanField
from wtforms.validators import DataRequired
from wtforms.validators import  Optional

from app.forms.measurements.base import validate_max_limit_f
from app.forms.measurements.base import validate_min_limit_f

import app
from app.forms.measurements.base import BaseMeasureForm
from wtforms.validators import DataRequired, NumberRange
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.duodem import MeasureServiceDuodem
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from app.forms import antennas
from app.forms.measurements.antenna_rotator import AntennaROTATORForm, AntennaROTATORFormFactory

MEASUREMENT_SLUG = 'duodem'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceDuodem
# TODO: recheck
labels = TypeLabelMap('duodem')


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class DuodemFormFactory():
    def create_form(self, data=None):
        print("creating duodem form")
        return DuodemForm(data=data)


class DuodemForm(BaseMeasureForm):
    miki_id = IntegerField()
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
            ('LOW NOISE', 'LOW NOISE'),
            ('NORMAL', 'NORMAL'),
            ('LOW DISTORSION', 'LOW DISTORSION')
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

    # Miki scelector
    ant_addr_first_f = SelectField(
        labels.get_label('ant_addr_first_f'),
        validators=[DataRequired('Antenna1 is required.')], default='01',
        choices=[
            ('00', 'Torles 1 [00]'),
            ('01', '---'),
            ('02', '---'),
            ('03', '---'),
            ('04', '---'),
            ('05', '---'),
            ('06', '---'),
            ('07', '---'),
            ('08', '---'),
            ('09', '---'),
            ('10', '---'),
            ('11', '---'),
            ('12', '---'),
            ('20', 'Torles 2 [20]'),
            ('21', '---'),
            ('22', '---'),
            ('23', '---'),
            ('24', 'URH Yagi H033 [24]'),
            ('25', 'URH Yagi H225 [25]'),
            ('26', '---'),
            ('27', 'URH Logp Hforg [26]'),
            ('28', '---'),
            ('29', '---'),
            ('30', 'URH LT Bot Vkor [30]'),
            ('31', 'DAB LT Yagi V033 [31]'),
            ('32', '---'),
            ('40', 'Toreles 4 [40]'),
            ('41', '---'),
            ('42', '---'),
            ('43', 'UHF LT Panel H033 [43]'),
            ('44', 'UHF Kathrein H225 [44]'),
            ('45', 'UHF Kathrein H180 [45]'),
            ('46', 'UHF Kathrein H330 [46]'),
            ('47', '---'),
            ('48', '---'),
            ('49', 'UHF LT Yagi H225 [49]'),
            ('50', '---'),
            ('51', 'UHF Kathrein H058 [51]'),
            ('52', '---')

        ])

    inst_addr_first_f = SelectField(
        labels.get_label('inst_addr_first_f'),
        validators=[DataRequired('Equipment is required.')], default='0',
        choices=[
            ('0', '---'),
            ('1', '---'),
            ('2', '---'),
            ('3', 'ESMB'),
            ('4', '---'),
            ('5', 'HP-4402')

        ])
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

