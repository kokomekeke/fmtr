from wtforms import IntegerField
from wtforms import SelectField
from wtforms import  BooleanField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from wtforms import DecimalField
from wtforms.validators import  Optional
from app.forms.measurements.base import validate_max_limit_f

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.urh_band_measure_hp import MeasureURHBandMeasureServiceHP

MEASUREMENT_SLUG = 'urh_band_measure_hp'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'


kernel = app.kernel()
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
    print("urh hp form")

    # four secondary meas


    start_f = IntegerField(labels.get_label('start_f'), validators=[
        DataRequired('Start is required.'),
        NumberRange(message='Start frequency must be between 9kHz and 3GHz.')
    ], default=89000000)

    stop_f = IntegerField(labels.get_label('stop_f'), validators=[
        DataRequired('Stop frequency is required.'),
        NumberRange(message='Stop frequency must be between 9kHz and 3GHz.'),
        GreaterThan('start_f', message='Stop frequency bust be larger than Start frequency.')
    ], default=90000000)

    rbw_f = SelectField(labels.get_label('rbw_f'), validators=[DataRequired('RBW is required.')], default=1000,
                        choices=[
                            ('1', '1 Hz'), ('3', '3 Hz'), ('10', '10 Hz'),('30', '3 Hz'), ('100', '100 Hz'), ('300', '300 Hz'),('1000', '1 kHz'), ('3000', '3 kHz'), ('10000', '10 kHz'), ('30000', '30 kHz'),
                            ('100000', '100 kHz'), ('300000', '300 kHz'), ('1000000', '1 MHz'), ('3000000', '3 MHz')
                        ])

    det_f = SelectField(labels.get_label('det_f'), validators=[DataRequired('Detector is required.')], default='PEAK',
                        choices=[ ('NEG', 'NEG'), ('POS', 'POS'), ('SAMP', 'SAMP'), ('AVER', 'AVER'),('RMS', 'RMS')
                        ])

    no_val_f = IntegerField(labels.get_label('no_val_f'), validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=101, max=3001, message='Number of values must be between 101 and 3001'),
    ], default=401)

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
        default='3')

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
        ], default='97')

    inp_att_f = SelectField(
        label=labels.get_label('inp_att_f'),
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
        default='0')

    sweep_time = IntegerField(
        label=labels.get_label('sweep_time'),
        default=100
    )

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

    ant_addr_f = SelectField(
        labels.get_label('ant_addr_f'),
        validators=[DataRequired('Antenna is required.')], default='5',
        choices=[
            ('1', 'SAT 1'),
            ('2', 'SAT 2'),
            ('3', 'SAT 3'),
            ('4', 'SAT 4'),
            ('5', 'MIKI ant. szelektor'),
            ('6', '---')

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

    miki_req_f = BooleanField(
        label=labels.get_label('miki_req_f'),

        default=False)

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
        ],
        default=-20)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=140)

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[
            DataRequired('Performance bandwidth is required.')
        ],
        default=99
    )
