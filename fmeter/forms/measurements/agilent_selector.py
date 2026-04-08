from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import fmeter
from fmeter.forms import antennas
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
# from fmeter.measurements.agilent_selector import MeasureServiceAgilentSELECTOR

MEASUREMENT_SLUG = 'agilent_selector'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceMikiSELECTOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class MikiSELECTORFormFactory():
    def create_form(self, data=None):
        print("creating miki form")
        return AgilentSELECTORForm(data=data)


class AgilentSELECTORForm(BaseMeasureForm):

    interval = IntegerField(
        labels.get_label('interval'), validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.')
        ], default=10)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1)

    ant_addr_first_f = SelectField(
        labels.get_label('ant_addr_first_f'),
        validators=[DataRequired('Antenna1 is required.')], default='21',
        choices=[
            ('21', '21'),
            ('22', '22'),
            ('23', '23'),
            ('24', '24'),
            ('25', '25'),
            ('26', '26'),
            ('27', '27'),
            ('28', '28'),
            ('29', '29'),
            ('30', '30'),
            ('31', '31'),
            ('32', '32'),
            ('41', '41'),
            ('42', '42'),
            ('43', '43'),
            ('44', '44'),
            ('45', '45'),
            ('46', '46'),
            ('47', '47'),
            ('48', '48'),
            ('49', '49'),
            ('50', '50'),
            ('51', '51'),
            ('52', '52')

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
