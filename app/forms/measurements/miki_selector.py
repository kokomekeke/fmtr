from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.miki_selector import MeasureServiceMikiSELECTOR

MEASUREMENT_SLUG = 'miki_selector'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceMikiSELECTOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class MikiSELECTORFormFactory():
    def create_form(self, data=None):
        print("creating miki form")
        return MikiSELECTORForm(data=data)


class MikiSELECTORForm(BaseMeasureForm):
    print("miki form")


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
        validators=[DataRequired('Antenna1 is required.')], default='SAMPLE',
        choices=[
            ('00', '0'),
            ('01', '1'),
            ('02', '2'),
            ('03', '3'),
            ('04', '4'),
            ('05', '5'),
            ('06', '6'),
            ('07', '7'),
            ('08', '8'),
            ('09', '9'),
            ('10', '10'),
            ('11', '11'),
            ('12', '12')

        ])

    ant_addr_second_f = SelectField(
        labels.get_label('ant_addr_second_f'),
        validators=[DataRequired('Antenna is required.')], default='SAMPLE',
        choices=[
            ('20', '20'),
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
            ('32', '32')
        ])

    ant_addr_third_f = SelectField(
        labels.get_label('ant_addr_third_f'),
        validators=[DataRequired('Antenna is required.')], default='SAMPLE',
        choices=[
            ('40', '40'),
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
        validators=[DataRequired('Antenna1 is required.')], default='SAMPLE',
        choices=[
            ('0', '0'),
            ('1', '1'),
            ('2', '2'),
            ('3', '3'),
            ('4', '4'),
            ('5', '5')

        ])

    inst_addr_second_f = SelectField(
        labels.get_label('inst_addr_second_f'),
        validators=[DataRequired('Antenna is required.')], default='SAMPLE',
        choices=[
            ('0', '0'),
            ('1', '1'),
            ('2', '2'),
            ('3', '3'),
            ('4', '4'),
            ('5', '5')
        ])

    inst_addr_third_f = SelectField(
        labels.get_label('inst_addr_third_f'),
        validators=[DataRequired('Antenna is required.')], default='SAMPLE',
        choices=[
            ('0', '0'),
            ('1', '1'),
            ('2', '2'),
            ('3', '3'),
            ('4', '4'),
            ('5', '5')
        ])