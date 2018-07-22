from wtforms import IntegerField
from wtforms import SelectField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired

import app
from app.forms import antennas
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
from app.label_map import TypeLabelMap
from app.measurements.esmb_urh import MeasureServiceEsmbURH
from app.models import Antenna, db_session

MEASUREMENT_SLUG = 'esmb_urh'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'

kernel = app.kernel()
measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceEsmbURH
labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator(MEASUREMENT_FORM_FACTORY)
class EsmbURHFormFactory():
    def create_form(self, data=None):
        print("creating esmb urh form")
        return EsmbURHForm(data=data)


class EsmbURHForm(BaseMeasureForm):
    miki_id = IntegerField()
    rotator_id = IntegerField()
    print("create only esmb form")
    det_f = SelectField(
        labels.get_label('det_f'),
        validators=[DataRequired('Detector is required.')],
        choices=[
            ('PEAK', 'PEAK'),
            ('AVG', 'AVG'),
            ('FAST', 'FAST'),
            ('RMS', 'RMS')
        ], default = 'RMS')

    interval = IntegerField(
        labels.get_label('interval'), validators=[
            DataRequired('Measurement length is required.'),
            GreaterThan(
                'period',
                allow_equal=True,
                message='Measurment length must be greater or equal to Sampling period.')
        ], default=120)

    period = IntegerField(
        labels.get_label('period'),
        validators=[
            DataRequired('Sampling period is required.')
        ], default=1)

    antenna = QuerySelectField(
        label=labels.get_label('antenna'),
        validators=[
            DataRequired('Antenna type is required.')
        ],
        query_factory=antennas(MEASUREMENT_SLUG),
        get_pk=lambda x: x.id,
        get_label=lambda x: x.name,
        default=Antenna.no_input_antenna())  # TODO: check when dbseed is changed


    frequency_f = IntegerField(
        labels.get_label('frequency_f'),
        validators=[
            DataRequired('Frequency is required')
        ],
        default=107800000)

    dem_f = SelectField(
        labels.get_label('dem_f'),
        validators=[DataRequired('Demodulation mode is required.')],
        choices=[
            ('AM', 'AM'),
            ('CW', 'CW'),
            ('USB', 'USB'),
            ('ISB', 'ISB'),
            ('FM', 'FM')
        ], default='FM')

    bw_f = SelectField(
        labels.get_label('bw_f'),
        validators=[
            DataRequired('KF bandwidth is required.')
        ], choices=[

            (9000, '9000'),
            (15000, '15000'),
            (30000, '30000'),
            (100000, '100000'),
            (120000, '120000'),
            (150000, '150000'),
            (250000, '250000'),
            (300000, '300000')

        ], default=300000, coerce=int)

    divider_f = SelectField(
        labels.get_label('divider_f'),
        validators=[DataRequired('Divider mode is required.')], choices=[
            ('LOW NOISE', 'LOW NOISE'),
            ('NORMAL', 'NORMAL'),
            ('LOW DISTORSION', 'LOW DISTORSION')
        ], default='NORMAL')

    meas_time_f = IntegerField(
        labels.get_label('meas_time_f'),
        validators=[
            DataRequired('Measurement time is required')
        ], default=200)
