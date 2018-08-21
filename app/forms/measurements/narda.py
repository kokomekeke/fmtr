from app.forms import antennas

from app.templates.measurements import narda
from flask import jsonify, request


from flask import Flask
app_flask = Flask(__name__)
Flask(__name__, template_folder="templates")
print('IMPORT APP.FORMS.MEASUREMENTS.NARDA')
from wtforms import IntegerField
from wtforms import SelectField
from wtforms import RadioField
from wtforms import FloatField
from wtforms import StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange, Optional

import app
from app.forms.measurements.base import BaseMeasureForm, validate_max_limit_f
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.narda import MeasureServiceNarda
from app.models import Antenna
from app.measurements.base import *
from flask import Blueprint

blueprint = Blueprint(
    'measurements.measurements',
    __name__,
    template_folder='../../templates'
)

MEASUREMENT_SLUG = 'narda'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceNarda
labels = TypeLabelMap(MEASUREMENT_SLUG)

@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class NardaFormFactory():
    def create_form(self, data=None):
        print("creating narda form")
        return NardaForm(data=data)


# TODO: the antenna name should be a uuid.

class NardaForm(BaseMeasureForm):
    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=1)
    current_id=1
    print('selected antenna id:'+str(current_id))
    #k=get_k_factor()
    #k_fact=k.get_factor(1) #INIT with default antenn id=1
    #k_fact = db_session.query(Antenna).get(1).k_factor
    start_f = IntegerField(
        labels.get_label('start_f'),
        validators=[
            DataRequired('Start frequency is required.'),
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
        default=100,
        choices=[
            ('10', '10 Hz'),
            ('20', '20 Hz'),
            ('30', '30 Hz'),
            ('50', '50 Hz'),
            ('100', '100 Hz'),
            ('200', '200 Hz'),
            ('300', '300 Hz'),
            ('500', '500 Hz'),
            ('1000', '1 kHz'),
            ('2000', '2 kHz'),
            ('3000', '3 kHz'),
            ('5000', '5 kHz'),
            ('10000', '10 kHz'),
            ('20000', '20 kHz')
        ])

    vbw_f = SelectField(
        labels.get_label('vbw_f'),
        validators=[
            DataRequired('VBW is required.')
        ],
        default=100,
        choices=[
            ('10', '10 Hz'),
            ('20', '20 Hz'),
            ('30', '30 Hz'),
            ('50', '50 Hz'),
            ('100', '100 Hz'),
            ('200', '200 Hz'),
            ('300', '300 Hz'),
            ('500', '500 Hz'),
            ('1000', '1 kHz')
        ])

    vbw_mode_f = RadioField(
        labels.get_label('vbw_mode_f'),
        validators=[
            DataRequired('VBW mode is required.')
        ],
        default='False',
        choices=[
            ('False', 'Off'),
            ('True', 'On')
        ])

    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[
            DataRequired('Detector is required.')
        ],
        default='RMS',
        choices=[
            ('OFF', 'OFF'),
            ('RMS', 'RMS'),
            ('PLUS_PEAK', 'PLUS_PEAK'),
            ('MINUS_PEAK', 'MINUS_PEAK')
        ])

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

    no_val_f = IntegerField(
        labels.get_label('no_val_f'), validators=[
            DataRequired('Number of values is required'),
            NumberRange(min=21, max=632891, message='Number of values must be between 21 and 632891.'),
        ],
        default=6001)

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            # GreaterThan('period', allow_equal=True, message='Measurement length must be greater or equal to Sampling period.')
        ],
        default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)


    tracemode_f = SelectField(
        labels.get_label('tracemode_f'),
        validators=[
            DataRequired('Trace mode is required')
        ],
        choices=[
            ('ACT', 'ACT'),
            ('AVG', 'AVG'),
            ('MAX', 'MAX'),
            ('MAX_AVG', 'MAX_AVG'),
            ('MIN', 'MIN'),
            ('MIN_AVG', 'MIN_AVG')
        ],
        default='ACT')

    avg_time_f = IntegerField(
        labels.get_label('avg_time_f'),
        validators=[
            DataRequired('AVG time is required.')
        ],
        default=60)

    avg_stat = RadioField(
        labels.get_label('avg_stat'),
        validators=[
            DataRequired('AVG stat is required.')
        ],
        default='False',
        choices=[
            ('False', 'Kikapcsolva'),
            ('True', 'Bekapcsolva')
        ])

    avg_mode_f = RadioField(
        labels.get_label('avg_mode_f'),
        validators=[DataRequired('AVG mode is required.')],
        default='NUMBER',
        choices=[
            ('NUMBER', 'NUMBER'),
            ('TIME', 'TIME')
        ])

    sweep_time = IntegerField(
        labels.get_label('sweep_time'),
        default=100)

    '''
    ref_level_f_sent = FloatField(
        labels.get_label('ref_level_f'),
        validators=[],
        default='107')

    inp_att_f_sent = FloatField(
        labels.get_label('inp_att_f'),
        validators=[],
        default=0)
    '''
    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True)
        ],
        default=40)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f
        ],
        default=140)

    # TODO the k_fact addition perform in html due to it changing
    #TODO this list generation should be performed in html due to changing k_fact
    #TODO generate list in html
    #TODO list is not necessary, a band required only which contains the ref level
    antenna_id = 1 #request.form['antenna']
    k_fact = db_session.query(Antenna).get(antenna_id).k_factor
    print('useing python+curr k_fact:'+str(k_fact))
    ref_level_f= FloatField(
        labels.get_label('ref_level_f'),
        validators=[
            DataRequired('Referencia szint szükséges!'),
        ],
        default='0')

    ref_level_normalized = FloatField(
        labels.get_label('ref_level_normalized'),
        validators=[
            DataRequired('Referencia szint szükséges!'),
        ],
        default='0')

    '''
    ref_level_f = SelectField(
           

            labels.get_label('ref_level_f'),
            validators=[
                DataRequired('Reference level is required.')
            ],
            choices=[
                ('-30', str(77 + k_fact)),
                ('-29', str(78 + k_fact)),
                ('-28', str(79 + k_fact)),
                ('-27', str(80 + k_fact)),
                ('-26', str(81 + k_fact)),
                ('-25', str(82 + k_fact)),
                ('-24', str(83 + k_fact)),
                ('-23', str(84 + k_fact)),
                ('-22', str(85 + k_fact)),
                ('-21', str(86 + k_fact)),
                ('-20', str(87+k_fact)),
                ('-19', str(88+k_fact)),
                ('-18', str(89+k_fact)),
                ('-17', str(90+k_fact)),
                ('-16', str(91+k_fact)),
                ('-15', str(92 + k_fact)),
                ('-14', str(93 + k_fact)),
                ('-13', str(94+ k_fact)),
                ('-12', str(95 + k_fact)),
                ('-11', str(96 + k_fact)),
                ('-10', str(97 + k_fact)),
                ('-9', str(98 + k_fact)),
                ('-8', str(99+ k_fact)),
                ('-7', str(100 + k_fact)),
                ('-6', str(101 + k_fact)),
                ('-5', str(102 + k_fact)),
                ('-4', str(103 + k_fact)),
                ('-3', str(104+ k_fact)),
                ('-2', str(105 + k_fact)),
                ('-1', str(106+ k_fact)),
                ('0', str(107 + k_fact)),
                ('1', str(108 + k_fact)),
                ('2', str(109 + k_fact)),
                ('3', str(110 + k_fact)),
                ('4', str(111 + k_fact)),
                ('5', str(112+ k_fact)),
                ('6', str(113 + k_fact)),
                ('7', str(114+ k_fact)),
                ('8', str(115 + k_fact)),
                ('9', str(116 + k_fact)),
                ('10', str(117 + k_fact)),
                ('11', str(118 + k_fact)),
                ('12', str(119 + k_fact)),
                ('13', str(120 + k_fact)),
                ('14', str(121 + k_fact)),
                ('15', str(122 + k_fact)),
                ('16', str(123 + k_fact)),
                ('17', str(124 + k_fact)),
                ('18', str(125 + k_fact)),
                ('19', str(126 + k_fact)),
                ('20', str(127 + k_fact))
            ],

            default='0')
    '''
    #TODO this should be performed in html, this directly come from ref_level
    inp_att_f = IntegerField(
        labels.get_label('inp_att_f'),
        validators=[
            DataRequired('Input attenuator is required.'),
            NumberRange(min=0, max=50)
        ],
        default='0')

    #TODO set to default antenna in html
    ant_k_fact = FloatField(
        labels.get_label('ant_k_fact'),
        validators=[
            DataRequired('Input attenuator is required.'),
            NumberRange(min=0, max=100)
        ],
        default='0')