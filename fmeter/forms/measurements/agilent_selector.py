from wtforms import IntegerField
from wtforms import SelectField
from wtforms.validators import DataRequired

import fmeter
from fmeter.forms.measurements.base import BaseMeasureForm
from fmeter.forms.validators import *
from fmeter.label_map import TypeLabelMap
from fmeter.measurements.agilent_selector import MeasureServiceAgilentSELECTOR

MEASUREMENT_SLUG = 'agilent_selector'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = fmeter.get_kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceAgilentSELECTOR
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class AgilentSELECTORFormFactory():
    def create_form(self, data=None):
        print("creating agilent selector form")
        return AgilentSELECTORForm(data=data)


class AgilentSELECTORForm(BaseMeasureForm):

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurement length must be greater or equal to Sampling period.'
            )
        ],
        default=10
    )

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ],
        default=1
    )

    # Első szint - antenna kiválasztás (12 db 4:1 MUX)
    ant_addr_first_f = SelectField(
        labels.get_label('ant_addr_first_f'),
        validators=[DataRequired('Antenna is required.')],
        default='111',
        choices=[
            # 1. MUX (111-114)
            ('111', 'Antenna 1'),
            ('112', 'Antenna 2'),
            ('113', 'Antenna 3'),
            ('114', 'Antenna 4'),
            # 2. MUX (121-124)
            ('121', 'Antenna 5'),
            ('122', 'Antenna 6'),
            ('123', 'Antenna 7'),
            ('124', 'Antenna 8'),
            # 3. MUX (131-134)
            ('131', 'Antenna 9'),
            ('132', 'Antenna 10'),
            ('133', 'Antenna 11'),
            ('134', 'Antenna 12'),
        ]
    )

    # Második szint - műszer kiválasztás (1 db 4:1 MUX)
    inst_addr_first_f = SelectField(
        labels.get_label('inst_addr_first_f'),
        validators=[DataRequired('Instrument is required.')],
        default='311',
        choices=[
            ('311', 'Vevő 1 (ESMB)'),
            ('312', 'Vevő 2 (HP-4402)'),
            ('313', 'Vevő 3'),
            ('314', 'Vevő 4'),
        ]
    )