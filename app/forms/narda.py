from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.validators import *
import app
from app.measurements.narda import MeasureNarda

kernel = app.kernel()
measure = kernel.service('narda')  # type: MeasureNarda


@kernel.service_decorator('narda_form_factory')
class NardaFormFactory():
    def create_form(self, data=None):
        return NardaForm(data=data)


def antennas():
    return measure.equipment_db.antennas.all()


class NardaForm(FlaskForm):
    start_f = IntegerField('Start frekvencia', validators=[
        DataRequired('Start frekvencia megadása kötelező.'),
        NumberRange(min=10000, max=30000000, message='Start frekvencia 10kHz és 30MHz között lehet.')
    ], default=12400000)

    stop_f = IntegerField('Stop frekvencia', validators=[
        DataRequired('Stop frekvencia megadása kötelező.'),
        NumberRange(min=10000, max=30000000, message='Stop frekvencia 10kHz és 30MHz között lehet.'),
        GreaterThan('start_f', message='Stop frekvencia nagyobb kell legyen mint a start frekvencia.')
    ], default=12600000)

    rbw_f = SelectField('RBW', validators=[DataRequired('RBW megadása kötelező.')], default=30, choices=[
        ('10', '10 Hz'), ('20', '20 Hz'), ('30', '30 Hz'), ('50', '50 Hz'), ('100', '100 Hz'), ('200', '200 Hz'),
        ('300', '300 Hz'), ('500', '500 Hz'), ('1000', '1 kHz'), ('2000', '2 kHz'), ('3000', '3 kHz'), ('5000', '5 kHz'),
        ('10000', '10 kHz'), ('20000', '20 kHz')
    ])

    vbw_f = SelectField('VBW', validators=[DataRequired('VBW megadása kötelező.')], default=100, choices=[
        ('10', '10 Hz'), ('20', '20 Hz'), ('30', '30 Hz'), ('50', '50 Hz'), ('100', '100 Hz'), ('200', '200 Hz'),
        ('300', '300 Hz'), ('500', '500 Hz'), ('1000', '1 kHz')
    ])

    vbw_mode_f = RadioField('VBW mód', validators=[DataRequired('VBW mód megadása kötelező.')], default='False', choices=[
        ('False', 'Kikapcsolva'), ('True', 'Bekapcsolva')
    ])

    det_f = SelectField('Detektor', validators=[DataRequired('Detektor megadása kötelező.')], default='RMS', choices=[
        ('OFF', 'OFF'), ('RMS', 'RMS'), ('PLUS_PEAK', 'PLUS_PEAK'), ('MINUS_PEAK', 'MINUS_PEAK')
    ])

    avg_f = SelectField('AVG szám', validators=[DataRequired('AVG szám megadása kötelező.')], default=4, choices=[
        ('4', '4'), ('8', '8'), ('16', '16'), ('32', '32'), ('64', '64'), ('128', '128'), ('256', '256')
    ])

    no_val_f = IntegerField('Értékek száma', validators=[
        DataRequired('Értékek számának megadása kötelező.'),
        NumberRange(min=21, max=632891, message='Értékek száma 21 és 632891 között lehet.'),
    ], default=20001)

    interval = IntegerField('Mérés időtartama', validators=[
        DataRequired('Mérés időtartamának megadása kötelező.'),
        # GreaterThan('period', allow_equal=True, message='Mérés időtartama nagyobb vagy egyenlő kell legyen mint a mintavételi periódus.')
    ], default=10)

    period = StringField('Mintavételi periódus', validators=[DataRequired('Mintavételi periódus megadása kötelező.')], default='1')

    antenna = QuerySelectField(label='Antenna típus', validators=[DataRequired('Antenna típusának megadása kötelező.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    tracemode_f = SelectField('Kijelző mód', validators=[DataRequired('Kijelző módjának megadása kötelező.')], choices=[
        ('ACT', 'ACT'), ('AVG', 'AVG'), ('MAX', 'MAX'), ('MAX_AVG', 'MAX_AVG'), ('MIN', 'MIN'), ('MIN_AVG', 'MIN_AVG')
    ], default='ACT')

    ref_level_f = SelectField('Referencia szint', validators=[DataRequired('Referencia szint megadása kötelező.')], choices=[
        ('-20', '-20'), ('-10', '-10'), ('0', '0'), ('10', '10'), ('20', '20')
    ], default='0')

    avg_time_f = IntegerField('AVG idő (mp)', validators=[DataRequired('AVG idő megadása kötelező.')], default=60)

    avg_stat = RadioField('AVG stat', validators=[DataRequired('AVG stat megadása kötelező.')], default='False', choices=[
        ('False', 'Kikapcsolva'), ('True', 'Bekapcsolva')
    ])

    avg_mode_f = RadioField('AVG mód', validators=[DataRequired('AVG mód megadása kötelező.')], default='NUMBER', choices=[
        ('NUMBER', 'NUMBER'), ('TIME', 'TIME')
    ])