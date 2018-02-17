from app.forms.widgets import FieldTextWidget, CheckBoxWidget

print('IMPORT APP.FORMS.MEASUREMENTS.BASE')
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField
from wtforms import StringField
from app.label_map import TypeLabelMap

labels = TypeLabelMap('base_measure')


class BaseMeasureForm(FlaskForm):
    keyword_attributes = [
        '_prefix',
        '_fields',
        'meta',
        '_errors'
    ]
    name = StringField(
        labels.get_label('name'),
        default="" + datetime.now().strftime("%Y%m%d"),
        # widget=FieldTextWidget(data_type='text')
    )
    auto_export = BooleanField(
        labels.get_label('auto_export'),
        default=False,
        # widget=CheckBoxWidget()
    )

    def input_parameter_keys(self):
        return self.__dict__.keys() - self.keyword_attributes

    def declare_property_widget(self, key, **kwargs):
        try:
            return getattr(self, key)(**kwargs)
        except Exception as e:
            print('ppppppppppppwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww')
            print(key)
            print(kwargs)
            return key + ':none-atr'

    def declare_property_label(self, key, **kwargs):
        try:
            p = getattr(self, key)
            pl = p.label
            return pl(**kwargs)
        except Exception as e:
            print('ppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp')
            print(key)
            print(kwargs)
            return key + ':none-label'
