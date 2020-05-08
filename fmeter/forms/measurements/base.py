import fmeter
from fmeter.forms.validators import GreaterThan, SmallerThan
from fmeter.forms.widgets import FieldTextWidget, CheckBoxWidget

from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField, ValidationError
from wtforms import StringField
from fmeter.label_map import TypeLabelMap

labels = TypeLabelMap('base_measure')


def validate_max_limit_f(form, field):
    other = form['min_limit_f']
    if field.data is not None and other.data is not None:
        GreaterThan('min_limit_f', message='Felső tolerancia nagyobb kell legyen, mint az alsó.')(form, field)


def validate_min_limit_f(form, field):
    other = form['max_limit_f']
    if field.data is not None and other.data is not None:
        SmallerThan('max_limit_f', message='Felső tolerancia nagyobb kell legyen, mint az alsó.')(form, field)


class BaseMeasureForm(FlaskForm):
    keyword_attributes = [
        '_prefix',
        '_fields',
        'meta',
        '_errors'
    ]
    name = StringField(
        labels.get_label('name'),
        # widget=FieldTextWidget(data_type='text')
    )
    auto_export = BooleanField(
        labels.get_label('auto_export'),
        default=False,
        # widget=CheckBoxWidget()
    )

    def __str__(self):
        return "<%s - MeasureForm>" % self.__class__.__name__

    def input_parameter_keys(self):
        return self.__dict__.keys() - self.keyword_attributes

    def declare_property_widget(self, key, **kwargs):
        try:
            return getattr(self, key)(**kwargs)
        except Exception as e:
            return key + ':none-atr'

    def declare_property_label(self, key, **kwargs):
        try:
            p = getattr(self, key)
            pl = p.label
            return pl(**kwargs)
        except Exception as e:
            return key + ':none-label'

    def validate(self):
        is_valid = super().validate()
        fmeter.get_kernel().app.logger.warning('Validate form for %s: %s' % (self._prefix, is_valid))
        return is_valid



