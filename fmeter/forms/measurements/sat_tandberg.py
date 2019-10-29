from datetime import datetime
from wtforms import IntegerField, SelectField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from wtforms.validators import  Optional

from fmeter.forms.measurements.base import validate_max_limit_f
from fmeter.forms.measurements.base import validate_min_limit_f
import fmeter
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.sat_tandberg import MeasureServiceSATTandberg

kernel = fmeter.get_kernel()
measure = kernel.service('sat_tandberg')  # type: MeasureServiceSATTandberg
labels = TypeLabelMap('sat_tandberg')


@kernel.service_decorator('sat_tandberg_form_factory')
class SATTandbergFormFactory():
    def create_form(self, data=None):
        print("creating sat form")
        return SATTandbergForm(data=data)


class SATTandbergForm(BaseMeasureForm):

    '''
    print("used args:self.check_parameters:ip_addr_f", "port_f", "symbol_rate_f", "fec_rate_f", "freq_set_f", "lnb_freq_f",
                               "freq_search_range_f", "pol_select_f", "lnb_switch_f", "lnb_22khz_f", "lnb_boost_f",
                               "spectr_sense_f", "inp_roll_off_f", "inp_mod_type_f", "outp_mode_f", "range_mode_f")
    '''
    fec_rate_f = SelectField(labels.get_label('fec_rate_f'), validators=[DataRequired('FEC rate is required.')], default='SAMPLE', choices=[
        ('1', 'None'), ('2', 'fec12'), ('3', 'fec23'), ('4', 'fec34'), ('5', 'fec56'), ('6', 'fec67'), ('7', 'fec78'), ('8', 'fec89'), ('9', 'Auto'), ('10', 'fec_0_32'), ('11', 'fec_0_45'), ('12', 'fec_0_62'), ('13', 'fec_0_69'), ('14', 'fec_0_88'), ('15', 'fec14'), ('16', 'fec13'), ('17', 'fec25'), ('18', 'fec35'), ('19', 'fec45'), ('20', 'fec910')
    ])

    symbol_rate_f = IntegerField(labels.get_label('symbol_rate_f'), validators=[DataRequired('symbol is required')], default=27500000)


    freq_set_f = IntegerField(labels.get_label('freq_set_f'), validators=[DataRequired('freq is required')], default=11957640)

    lnb_freq_f = IntegerField(labels.get_label('lnb_freq_f'), validators=[DataRequired('lnb freq is required')], default=10600000)

    freq_search_range_f = IntegerField(labels.get_label('freq_search_range_f'), validators=[DataRequired('freq search range is required')], default=5000)


    pol_select_f = SelectField(labels.get_label('pol_select_f'), validators=[DataRequired('Demodulation mode is required.')],
                        choices=[
                            ('1', 'V'), ('2', 'H')
                        ], default='V')

    lnb_switch_f = SelectField(labels.get_label('lnb_switch_f'),
                               validators=[DataRequired('Demodulation mode is required.')],
                               choices=[
                                   ('1', 'OFF'), ('2', 'ON')
                               ], default='OFF')

    lnb_22khz_f = SelectField(labels.get_label('lnb_22khz_f'),
                               validators=[DataRequired('Demodulation mode is required.')],
                               choices=[
                                   ('1', 'Disabled'), ('2', 'Enabled')
                               ], default='Disabled')



    spectr_sense_f = SelectField(labels.get_label('spectr_sense_f'),
                              validators=[DataRequired('Demodulation mode is required.')],
                              choices=[
                                  ('1', 'Auto'), ('2', 'Normal'), ('3', 'Inverted')
                              ], default='Normal')

    inp_roll_off_f = SelectField(labels.get_label('inp_roll_off_f'),
                                 validators=[DataRequired('Demodulation mode is required.')],
                                 choices=[
                                     ('1', '20%'), ('2', '35%'), ('3', '25%')
                                 ], default='20%')

    inp_mod_type_f = SelectField(labels.get_label('inp_mod_type_f'),
                              validators=[DataRequired('Demodulation mode is required.')],
                              choices=[
                                  ('1', 'DVBS'), ('2', 'DVBS2')
                              ], default='DVBS2')



    input_no_f = SelectField(labels.get_label('input_no_f'),
                              validators=[DataRequired('Input number is required.')],
                              choices=[
                                  ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4')
                              ], default='4')

    interval = IntegerField(labels.get_label('interval'), validators=[
        DataRequired('Measurement length is required.'),
        GreaterThan('period', allow_equal=True, message='Measurment length must be greater or equal to Sampling period.')
    ], default=10)

    period = IntegerField(labels.get_label('period'), validators=[DataRequired('Sampling period is required.')], default=1)

    min_limit_f = IntegerField(
        labels.get_label('min_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_min_limit_f,
        ],
        default=-20)

    max_limit_f = IntegerField(
        labels.get_label('max_limit_f'),
        validators=[
            Optional(strip_whitespace=True),
            validate_max_limit_f,
        ],
        default=140)
    min_limit_cnr_margin = IntegerField(
        labels.get_label('min_limit_cnr_margin'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_min_limit_f,
        ],
        default=0)

    max_limit_cnr_margin = IntegerField(
        labels.get_label('max_limit_cnr_margin'),
        validators=[
            Optional(strip_whitespace=True),
            #validate_max_limit_f,
        ],
        default=140)





