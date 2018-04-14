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
        validators=[DataRequired('Antenna1 is required.')], default='01',
        choices=[
            ('00', 'Toreles'),
            ('01', '---'),
            ('02', '---'),
            ('03', '---'),
            ('04', '---'),
            ('05', '---'),
            ('06', '---'),
            ('07', '---'),
            ('08', '---'),
            ('09', '---'),
            ('10', '---'),
            ('11', '---'),
            ('12', '---')

        ])

    ant_addr_second_f = SelectField(
        labels.get_label('ant_addr_second_f'),
        validators=[DataRequired('Antenna is required.')], default='30',
        choices=[
            ('20', 'Torles'),
            ('21', '---'),
            ('22', '---'),
            ('23', '---'),
            ('24', 'URH Yagi H033'),
            ('25', 'URH Yagi H225'),
            ('26', '---'),
            ('27', 'URH Logp Hforg'),
            ('28', '---'),
            ('29', '---'),
            ('30', 'URH LT Bot Vkor'),
            ('31', 'DAB LT Yagi V033'),
            ('32', '---')
        ])

    ant_addr_third_f = SelectField(
        labels.get_label('ant_addr_third_f'),
        validators=[DataRequired('Antenna is required.')], default='43',
        choices=[
            ('40', 'Toreles'),
            ('41', '---'),
            ('42', '---'),
            ('43', 'UHF LT Panel H033'),
            ('44', 'UHF Kathrein H225'),
            ('45', 'UHF Kathrein H180'),
            ('46', 'UHF Kathrein H330'),
            ('47', '---'),
            ('48', '---'),
            ('49', 'UHF LT Yagi H225'),
            ('50', '---'),
            ('51', 'UHF Kathrein H058'),
            ('52', '---')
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

    inst_addr_second_f = SelectField(
        labels.get_label('inst_addr_second_f'),
        validators=[DataRequired('Equipment is required.')], default='3',
        choices=[
            ('0', '---'),
            ('1', '---'),
            ('2', '---'),
            ('3', 'ESMB'),
            ('4', '---'),
            ('5', 'HP-4402')
        ])

    inst_addr_third_f = SelectField(
        labels.get_label('inst_addr_third_f'),
        validators=[DataRequired('Equipmenta is required.')], default='5',
        choices=[
            ('0', '---'),
            ('1', '---'),
            ('2', '---'),
            ('3', 'ESMB'),
            ('4', '---'),
            ('5', 'HP-4402')
        ])