from datetime import datetime
from wtforms import IntegerField, SelectField, RadioField, DecimalField, StringField
from wtforms.ext.sqlalchemy.fields import QuerySelectField
from wtforms.validators import DataRequired
from app.forms.measurements.base import BaseMeasureForm
from app.forms.validators import *
import app
from app.label_map import TypeLabelMap
from app.measurements.field_strength_esmb_fft import MeasureFieldStrengthESMBFFT
from app.models import Antenna,GlobalVar
kernel = app.kernel()
measure = kernel.service('field_strength_esmb_fft')  # type: MeasureFieldStrengthESMBFFT
labels = TypeLabelMap('field_strength_esmb_fft')


@kernel.service_decorator('field_strength_esmb_fft_form_factory')
class FieldStrengthESMBFFTFormFactory():
    def create_form(self, data=None):
        print("esmb fft form creating")
        return FieldStrengthESMBFFTForm(data=data)


def antennas():
    sess = kernel.service("db").session
    antennak = sess.query(Antenna).filter(Antenna.equipments.any(slug=measure.equipment_db.slug)).all()
    return antennak

def mixers():
    sess = kernel.service("db").session
    mixer_value = sess.query(GlobalVar).filter(GlobalVar.name=="ESMB-FFT mixer")
    #mixer_value=mixerek[0].k_factor
    #print('mixer value:'+str(mixer_value))
    return mixer_value


class FieldStrengthESMBFFTForm(BaseMeasureForm):
    print("esmb fft form")
    antenna = QuerySelectField(label=labels.get_label('antenna'),validators=[DataRequired('Antenna type is required.')],query_factory=antennas, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    mixer_factor = QuerySelectField(label=labels.get_label('mixer_factor'),validators=[DataRequired('Mixer value required.')],query_factory=mixers, get_pk=lambda x: x.id, get_label=lambda x: x.name, default=1)

    #mixer_factor = IntegerField(labels.get_label('mixer_factor'), validators=[DataRequired('Factor is required')], default=10)

    frequency_f = IntegerField(labels.get_label('frequency_f'), validators=[DataRequired('Frequency is required')], default=75000)

    avg_time_f = IntegerField(labels.get_label('avg_time_f'), validators=[DataRequired('AVG time is required.')], default=60)

    avg_mode_f = RadioField(labels.get_label('avg_mode_f'), validators=[DataRequired('AVG mode is required.')], choices=[
        ('LINEAR', 'LINEAR'), ('MAXHOLD', 'MAXHOLD')
    ], default='LINEAR')

    span_f = SelectField(labels.get_label('span_f'), validators=[DataRequired('FFT bandwidth is required.')], choices=[
        (1, '1'), (2, '2'), (5, '5'), (10, '10'), (20, '20'), (50, '50'),
        (100, '100'), (200, '200'), (500, '500'), (1000, '1000'), (2000, '2000'),
        (5000, '5000'), (10000, '10000')
    ], coerce=int, default=200)

    window_f = SelectField(
        labels.get_label('window_f'),
        validators=[DataRequired('FFT window function is required')], choices=[
            ('HANNING', 'HANNING'), ('RECT', 'RECT'), ('FLATPASS', 'FLATPASS'),
            ('MINIMUM', 'MINIMUM')
        ], default='HANNING')

    obw = DecimalField(
        labels.get_label('obw'),
        validators=[DataRequired('Performance bandwidth is required.')],
        default=99)

    delay_time = StringField(labels.get_label('delay_time'), default=10)

    remain_time = IntegerField(labels.get_label('remain_time'), default=0)