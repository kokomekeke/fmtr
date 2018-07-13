from wtforms import IntegerField, SelectField
from wtforms.validators import DataRequired

import app
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.duodem import MeasureServiceDuodem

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
    esmb_id=IntegerField()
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