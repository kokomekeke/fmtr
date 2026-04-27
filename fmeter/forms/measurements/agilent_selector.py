from wtforms import IntegerField, SelectField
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


@kernel.service_decorator('agilent_selector_form_factory')
class AgilentSELECTORFormFactory:
    def create_form(self, data=None):
        return AgilentSELECTORForm(data=data)

class AgilentSELECTORForm(BaseMeasureForm):

    interval = IntegerField(
        labels.get_label('interval'),
        validators=[DataRequired()],
        default=10
    )

    period = IntegerField(
        labels.get_label('period'),
        validators=[DataRequired()],
        default=1
    )

    # ANTENNAK
    ant_addr_first_f = SelectField(
        labels.get_label('ant_addr_first_f'),
        choices=[
            ('111','Ant 1'), ('112','Ant 2'), ('113','Ant 3'), ('114','Ant 4'),
            ('121','Ant 5'), ('122','Ant 6'), ('123','Ant 7'), ('124','Ant 8'),
            ('211','Ant 9'), ('212','Ant 10'), ('213','Ant 11'), ('214','Ant 12'),
        ],
        default='111',
        validators=[DataRequired()]
    )

    # KÖZTES RÉTEG
    mid_addr_first_f = SelectField(
        labels.get_label('mid_addr_first_f'),
        choices=[
            ('311','Mid 1'),
            ('312','Mid 2'),
            ('313','Mid 3'),
            ('314','Mid 4'),
        ],
        default='311',
        validators=[DataRequired()]
    )

    # VEVŐK
    inst_addr_first_f = SelectField(
        labels.get_label('inst_addr_first_f'),
        choices=[
            ('321','RX 1'),
            ('322','RX 2'),
            ('323','RX 3'),
            ('324','RX 4'),
        ],
        default='321',
        validators=[DataRequired()]
    )