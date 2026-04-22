from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import fmeter

from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.adam_relay import MeasureServiceAdamRELAY

MEASUREMENT_SLUG = 'adam_relay'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceAdamRELAY
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class AdamRELAYFormFactory():
    def create_form(self, data=None):
        print("creating adam form")
        return AdamRELAYForm(data=data)


class AdamRELAYForm(BaseMeasureForm):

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

    ant_addr_f = SelectField(
        labels.get_label('ant_addr_f'),
        validators=[DataRequired('Antenna is required.')], default='5',
		choices=[
            ('1', 'SAT 1'),
            ('2', 'SAT 2'),
            ('3', 'SAT 3'),
            ('4', 'SAT 4'),
            # ('5', 'MIKI ant. szelektor'),
            ('5', 'AGILENT ant. szelektor'),
            ('6', '---')

        ], coerce=str)
