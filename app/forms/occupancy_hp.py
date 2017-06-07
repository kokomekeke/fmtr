from flask_wtf import FlaskForm
from wtforms import SubmitField, IntegerField, SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.validators import *
import app
from app.measurements.occupancy_hp import MeasureOccupancyHP

measure = app.kernel().service('occupancy_hp')  # type: MeasureOccupancyHP


def antennas():
    return measure.equipment.antennas.all()


class OccupancyHPForm(FlaskForm):
    start_f = IntegerField('Start frekvencia (Hz)', validators=[
        DataRequired('Start frekvencia megadása kötelező.'),
        NumberRange(min=10000, max=30000000, message='Start frekvencia 10kHz és 30MHz között lehet.')
    ], default=10000)

    stop_f = IntegerField('Stop frekvencia (Hz)', validators=[
        DataRequired('Stop frekvencia megadása kötelező.'),
        NumberRange(min=10000, max=30000000, message='Stop frekvencia 10kHz és 30MHz között lehet.'),
        GreaterThan('start_f', message='Stop frekvencia nagyobb kell legyen mint a start frekvencia.')
    ], default=20000)

    rbw_f = SelectField('RBW (Hz)', validators=[DataRequired('RBW megadása kötelező.')], default=1000, choices=[
        ('1000', '1 kHz'), ('3000', '3 kHz'), ('10000', '10 kHz'), ('30000', '30 kHz'),
        ('100000', '100 kHz'), ('300000', '300 kHz'), ('1000000', '1 MHz'), ('3000000', '3 MHz')
    ])

    vbw_f = SelectField('VBW (Hz)', validators=[DataRequired('VBW megadása kötelező.')], default=10, choices=[
        ('10', '10 Hz'), ('20', '20 Hz'), ('30', '30 Hz'), ('50', '50 Hz'), ('100', '100 Hz'), ('200', '200 Hz'),
        ('300', '300 Hz'), ('500', '500 Hz'), ('1000', '1 kHz')
    ])

    det_f = SelectField('Detektor', validators=[DataRequired('Detektor megadása kötelező.')], default='SAMPLE', choices=[
        ('SAMPLE', 'SAMPLE'), ('PEAK', 'PEAK')
    ])

    no_val_f = IntegerField('Értékek száma', validators=[
        DataRequired('Értékek számának megadása kötelező.'),
        NumberRange(min=401, max=401, message='Értékek száma 401 és 401 között lehet.'),
    ], default=401)

    interval = IntegerField('Mérés időtartama (mp)', validators=[
        DataRequired('Mérés időtartamának megadása kötelező.'),
        GreaterThan('period', allow_equal=True, message='Mérés időtartama nagyobb vagy egyenlő kell legyen mint a mintavételi periódus.')
    ], default=10)

    period = IntegerField('Mintavételi periódus (mp)', validators=[DataRequired('Mintavételi periódus megadása kötelező.')], default=1)

    antenna = QuerySelectField(label='Antenna típus', validators=[DataRequired('Antenna típusának megadása kötelező.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    tracemode_f = SelectField('Kijelző mód', validators=[DataRequired('Kijelző módjának megadása kötelező.')], choices=[
        ('MH', 'MH'), ('OFF', 'OFF')], default='MH')

    rbw_vbw_f = SelectField('VBW/RBW arány', validators=[DataRequired('VBW/RBW arány megadása kötelező.')], choices=[
        ('0.1', '0.1'), ('0.3', '0.3'), ('1', '1'), ('3', '3'), ('10', '10')
    ], default='0.1')

    sweeptime_f = IntegerField('Sweep Time', validators=[
        DataRequired('Sweep Time megadása kötelező.'),
        NumberRange(min=20, max=100000, message='Sweep Time 20 és 100000 között lehet.'),
    ], default=20)

    ref_level_f = SelectField('Referencia szint', validators=[DataRequired('Referencia szint megadása kötelező.')], choices=[
        ('-20', '-20'), ('-10', '-10'), ('0', '0'), ('10', '10'), ('20', '20')
    ], default='0')

    inp_att_f = SelectField('Bemeneti csillapító', validators=[DataRequired('Bemeneti csillapító megadása kötelező.')], choices=[
        ('-1 (AUTO)', '-1 (AUTO)'), ('0', '0'), ('10', '10'), ('20', '20'), ('30', '30'), ('40', '40')
    ], default='0')

    submit = SubmitField('Start')
