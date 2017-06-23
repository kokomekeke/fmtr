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
    start_f = IntegerField('Start frequency', validators=[
        DataRequired('Start frequency is required.'),
        NumberRange(min=10000, max=30000000, message='Start frequency must be between 10kHz and 30MHz.')
    ], default=12400000)

    stop_f = IntegerField('Stop frequency', validators=[
        DataRequired('Stop frequency is required.'),
        NumberRange(min=10000, max=30000000, message='Stop frequency must be between 10kHz and 30MHz.'),
        GreaterThan('start_f', message='Stop frequency bust be larger than Start frequency.')
    ], default=12600000)

    rbw_f = SelectField('RBW', validators=[DataRequired('RBW is required.')], default=30, choices=[
        ('10', '10 Hz'), ('20', '20 Hz'), ('30', '30 Hz'), ('50', '50 Hz'), ('100', '100 Hz'), ('200', '200 Hz'),
        ('300', '300 Hz'), ('500', '500 Hz'), ('1000', '1 kHz'), ('2000', '2 kHz'), ('3000', '3 kHz'), ('5000', '5 kHz'),
        ('10000', '10 kHz'), ('20000', '20 kHz')
    ])

    vbw_f = SelectField('VBW', validators=[DataRequired('VBW is required.')], default=100, choices=[
        ('10', '10 Hz'), ('20', '20 Hz'), ('30', '30 Hz'), ('50', '50 Hz'), ('100', '100 Hz'), ('200', '200 Hz'),
        ('300', '300 Hz'), ('500', '500 Hz'), ('1000', '1 kHz')
    ])

    vbw_mode_f = RadioField('VBW mode', validators=[DataRequired('VBW mode is required.')], default='False', choices=[
        ('False', 'Off'), ('True', 'On')
    ])

    det_f = SelectField('Detector', validators=[DataRequired('Detector is required.')], default='RMS', choices=[
        ('OFF', 'OFF'), ('RMS', 'RMS'), ('PLUS_PEAK', 'PLUS_PEAK'), ('MINUS_PEAK', 'MINUS_PEAK')
    ])

    avg_f = SelectField('AVG number', validators=[DataRequired('AVG numer is required.')], default=4, choices=[
        ('4', '4'), ('8', '8'), ('16', '16'), ('32', '32'), ('64', '64'), ('128', '128'), ('256', '256')
    ])

    no_val_f = IntegerField('Number of values', validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=21, max=632891, message='Number of values must be between 21 and 632891.'),
    ], default=20001)

    interval = IntegerField('Measurement length', validators=[
        DataRequired('Measurement length is required.'),
        # GreaterThan('period', allow_equal=True, message='Measurement length must be greater or equal to Sampling period.')
    ], default=10)

    period = StringField('Sampling period', validators=[DataRequired('Sampling period is required.')], default='1')

    antenna = QuerySelectField(label='Antenna type', validators=[DataRequired('Antenna type is required.')],
                                 query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    tracemode_f = SelectField('Trqace mode', validators=[DataRequired('Trace mode is required')], choices=[
        ('ACT', 'ACT'), ('AVG', 'AVG'), ('MAX', 'MAX'), ('MAX_AVG', 'MAX_AVG'), ('MIN', 'MIN'), ('MIN_AVG', 'MIN_AVG')
    ], default='ACT')

    ref_level_f = SelectField('Reference level', validators=[DataRequired('Reference level is required.')], choices=[
        ('-20', '-20'), ('-10', '-10'), ('0', '0'), ('10', '10'), ('20', '20')
    ], default='0')

    avg_time_f = IntegerField('AVG time', validators=[DataRequired('AVG time is required.')], default=60)

    avg_stat = RadioField('AVG stat', validators=[DataRequired('AVG stat is required.')], default='False', choices=[
        ('False', 'Kikapcsolva'), ('True', 'Bekapcsolva')
    ])

    avg_mode_f = RadioField('AVG mode', validators=[DataRequired('AVG mode is required.')], default='NUMBER', choices=[
        ('NUMBER', 'NUMBER'), ('TIME', 'TIME')
    ])