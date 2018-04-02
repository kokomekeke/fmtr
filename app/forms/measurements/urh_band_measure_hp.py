from flask_wtf import FlaskForm
from wtforms import SubmitField, IntegerField, SelectField, BooleanField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired, NumberRange
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.urh_band_measure_hp import MeasureURHBandMeasureServiceHP
from datetime import datetime

from app.models import Antenna

kernel = app.kernel()
measure = kernel.service('urh_band_measure_hp')  # type: MeasureURHBandMeasureServiceHP
labels = TypeLabelMap('urh_band_measure_hp')


@kernel.service_decorator('urh_band_measure_hp_form_factory')
class URHBandMeasureHPFormFactory():
    def create_form(self, data=None):
        print("creating urh hp form")
        return URHBandMeasureHPForm(data=data)


def antennas():
    print("getting antennas for urh hp")
    # return measure.equipment_db.antennas.all()
    return measure.equipment_db.antennas


class URHBandMeasureHPForm(BaseMeasureForm):
    print("urh hp form")

    # four secondary meas
    adam_id = IntegerField()

    rotator_id = IntegerField()

    miki_id = IntegerField()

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
                            ('1000', '1 kHz'), ('3000', '3 kHz'), ('10000', '10 kHz'), ('30000', '30 kHz'),
                            ('100000', '100 kHz'), ('300000', '300 kHz'), ('1000000', '1 MHz'), ('3000000', '3 MHz')
                        ])

    det_f = SelectField(labels.get_label('det_f'), validators=[DataRequired('Detector is required.')], default='PEAK',
                        choices=[
                            ('PEAK', 'PEAK'), ('NEG', 'NEG'), ('POS', 'POS'), ('SAMP', 'SAMP')
                        ])

    no_val_f = IntegerField(labels.get_label('no_val_f'), validators=[
        DataRequired('Number of values is required'),
        NumberRange(min=401, max=401, message='Number of values must be between 401 and 401'),
    ], default=401)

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
        query_factory=antennas,
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=Antenna.no_input_antenna())  # TODO: check when dbseed is changed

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
