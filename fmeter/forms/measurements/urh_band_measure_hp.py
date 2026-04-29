from wtforms import IntegerField
from wtforms import SelectField
from wtforms import  BooleanField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from wtforms import DecimalField
from wtforms.validators import  Optional
from fmeter.forms.measurements.base import validate_max_limit_f

import fmeter
from fmeter.forms import antennas
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.urh_band_measure_hp import MeasureURHBandMeasureServiceHP

MEASUREMENT_SLUG = 'urh_band_measure_hp'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'


kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureURHBandMeasureServiceHP
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class URHBandMeasureHPFormFactory():
    def create_form(self, data=None):
        print("creating urh hp form for hp")
        return URHBandMeasureHPForm(data=data)
#
#
# def antennas():
#     print("getting antennas for urh hp")
#     # return measure.equipment_db.antennas.all()
#     return measure.equipment_db.antennas


class URHBandMeasureHPForm(BaseMeasureForm):
    start_f = IntegerField(labels.get_label('start_f'), validators=[
        DataRequired('Start is required.'),
        NumberRange(message='Start frequency must be between 9kHz and 3GHz.')
    ], default=89000000)

    stop_f = IntegerField(labels.get_label('stop_f'), validators=[
        DataRequired('Stop frequency is required.'),
        NumberRange(message='Stop frequency must be between 9kHz and 3GHz.'),
        GreaterThan('start_f', message='Stop frequency bust be larger than Start frequency.')
    ], default=90000000)

    rbw_f = SelectField(labels.get_label('rbw_f'), validators=[DataRequired('RBW is required.')], default=100,
                        choices=[
                            ('1', '1 Hz'), ('3', '3 Hz'), ('10', '10 Hz'),('30', '3 Hz'), ('100', '100 Hz'), ('300', '300 Hz'),('1000', '1 kHz'), ('3000', '3 kHz'), ('10000', '10 kHz'), ('30000', '30 kHz'),
                            ('100000', '100 kHz'), ('300000', '300 kHz'), ('1000000', '1 MHz'), ('3000000', '3 MHz')
                        ])

    det_f = SelectField(labels.get_label('det_f'), validators=[DataRequired('Detector is required.')], default='RMS',
                        choices=[ ('NEG', 'NEG'), ('POS', 'POS'), ('SAMP', 'SAMP'), ('AVER', 'AVER'),('RMS', 'RMS')
                        ])

    no_val_f = IntegerField(labels.get_label('no_val_f'), validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=101, max=1001, message='Number of values must be between 101 and 1001'),
    ], default=501)

    avg_number_f = IntegerField(labels.get_label('avg_number_f'), validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=1, max=4000, message='Number of values must be between 1 and 4000'),
    ], default=1)

    interval = IntegerField(
        label=labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan('period', allow_equal=True,
                        message='Measurment length must be greater or equal to Sampling period.')
        ],
        default=10
    )

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')],
                          default=1)

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=4)  # TODO: check when dbseed is changed

    tracemode_f = SelectField(
        labels.get_label('tracemode_f'),
        validators=[
            DataRequired('Trace mode is required.')
        ],
        choices=[
            ('WRIT', 'CLEAR/WRITE'),
            ('MAXH', 'MAXHOLD'),
            ('MINH', 'MINHOLD'),
            ('VIEW', 'VIEW'),
            ('BLAN', 'BLANK')
        ],
        default='OFF')

    rbw_vbw_f = SelectField(
        label=labels.get_label('rbw_vbw_f'),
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
        default='-1')

    ref_level_f = SelectField(
        label=labels.get_label('ref_level_f'),
        validators=[
            DataRequired('Reference level is required.')
        ],
        choices=[
            ('-80', '27'),
            ('-70', '37'),
            ('-60', '47'),
            ('-50', '57'),
            ('-40', '67'),
            ('-30', '77'),
            ('-20', '87'),
            ('-10', '97'),
            ('0', '107'),
            ('10', '117'),
            ('0', '127')
        ], default='-50')

    inp_att_f = SelectField(
        label=labels.get_label('inp_att_f'),
        validators=[
            DataRequired('Input damping is required.')
        ],
        choices=[
            ('-1', '-1 (AUTO)'),
            ('0', '0'),
            ('10', '10'),
            ('20', '20'),
            ('30', '30'),
            ('40', '40')
        ],
        default='0')

    sweep_time = IntegerField(
        label=labels.get_label('sweep_time'),
        default=100
    )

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

    ant_addr_f = SelectField(
        labels.get_label('ant_addr_f'),
        validators=[DataRequired('Antenna is required.')], default='6',
        choices=[
            ('1', 'SAT 1'),
            ('2', 'SAT 2'),
            ('3', 'SAT 3'),
            ('4', 'SAT 4'),
            # ('5', 'MIKI ant. szelektor'),
            ('5', 'AGILENT ant. szelektor'),
            ('6', 'RH')

        ], coerce=str)

    lo_freq_f = IntegerField(
        label=labels.get_label('lo_freq_f'),
        validators=[
            # DataRequired(message='%s megadása szükséges' % labels.get_label('set_pos_f')),
            NumberRange(min=0, max=3000000000, message='Frekvencia értéke 0 és 3 GHz között kell legyen.')
        ],
        default=0)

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

    rot_req_f = BooleanField(
        label=labels.get_label('rot_req_f'),

        default=False)

    # miki_req_f = BooleanField(
    #     label=labels.get_label('miki_req_f'),
    #
    #     default=False)

    agilent_req_f = BooleanField(
        label=labels.get_label('agilent_req_f'),

        default=False)

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
        ],
        )

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        )

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99
    )
