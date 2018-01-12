from flask_wtf import FlaskForm
from wtforms import SubmitField, IntegerField, SelectField, BooleanField,StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.occupancy_hp import MeasureOccupancyHP
from datetime import datetime
kernel = app.kernel()
measure = kernel.service('occupancy_hp')  # type: MeasureOccupancyHP
labels = TypeLabelMap('occupancy_hp')


@kernel.service_decorator('occupancy_hp_form_factory')
class OccupancyHPFormFactory():
    def create_form(self, data=None):
        print("creating occupancy hp form")
        return OccupancyHPForm(data=data)


def antennas():
    print("getting antennas for occupancy hp")
    # return measure.equipment_db.antennas.all()
    return measure.equipment_db.antennas


class OccupancyHPForm(BaseMeasureForm):
    print("occupancy hp form")
    start_f = IntegerField(labels.get_label('start_f'), validators=[
        DataRequired('Start is required.'),
        NumberRange(min=10000, max=30000000, message='Start frequency must be between 10kHz and 30MHz.')
    ], default=12400000)

    stop_f = IntegerField(labels.get_label('stop_f'), validators=[
        DataRequired('Stop frequency is required.'),
        NumberRange(min=10000, max=30000000, message='Stop frequency must be between 10kHz and 30MHz.'),
        GreaterThan('start_f', message='Stop frequency bust be larger than Start frequency.')
    ], default=12600000)

    rbw_f = SelectField(labels.get_label('rbw_f'), validators=[DataRequired('RBW is required.')], default=1000, choices=[
        ('1000', '1 kHz'), ('3000', '3 kHz'), ('10000', '10 kHz'), ('30000', '30 kHz'),
        ('100000', '100 kHz'), ('300000', '300 kHz'), ('1000000', '1 MHz'), ('3000000', '3 MHz')
    ])

    det_f = SelectField(labels.get_label('det_f'), validators=[DataRequired('Detector is required.')], default='SAMPLE', choices=[
        ('SAMPLE', 'SAMPLE'), ('PEAK', 'PEAK')
    ])

    no_val_f = IntegerField(labels.get_label('no_val_f'), validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=401, max=401, message='Number of values must be between 401 and 401'),
    ], default=401)

    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')], default=1)

    antenna = QuerySelectField(label=labels.get_label('antenna'), validators=[DataRequired('Antenna type is required.')],
                               query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    tracemode_f = SelectField(labels.get_label('tracemode_f'), validators=[DataRequired('Trace mode is required.')], choices=[
        ('MH', 'MH'), ('OFF', 'OFF')], default='OFF')

    rbw_vbw_f = SelectField(labels.get_label('rbw_vbw_f'), validators=[DataRequired('VBW/RBW rate is required.')], choices=[
        ('-1', 'AUTO'), ('0.1', '0.1'), ('0.3', '0.3'), ('1', '1'), ('3', '3'), ('10', '10')
    ], default='3')

    ref_level_f = SelectField(labels.get_label('ref_level_f'), validators=[DataRequired('Reference level is required.')], choices=[
<<<<<<< HEAD
        ('-40', '67'), ('-30', '77'),('-20', '87'), ('-10', '97'), ('0', '107'), ('10', '117'), ('0', '127')
=======
        ('-40', '67'), ('-30', '77'),('-20', '87'), ('-10', '97'), ('0', '107'), ('10', '117'), ('20', '127')
>>>>>>> 0ab43ea8a3e7592c76df69fbd929a4a9e1834433
    ], default='107')


    inp_att_f = SelectField(labels.get_label('inp_att_f'), validators=[DataRequired('Input damping is required.')], choices=[
        ('-1 (AUTO)', '-1 (AUTO)'), ('0', '0'), ('10', '10'), ('20', '20'), ('30', '30'), ('40', '40')
    ], default='0')



    name = StringField(labels.get_label('name'), default="HPSávfoglaltság" + datetime.now().strftime("%Y%m%d"))

    sweep_time = IntegerField(labels.get_label('sweep_time'), validators=[DataRequired('SWE')], default=100)

