from wtforms import IntegerField


class IntegerFieldWithDefault(IntegerField):
    def __init__(self, label=None, validators=None, **kwargs):
        """
         FrequencyField létrehozásánál fut le,
         :param label, validators:
            eltárolja késöbbre a confignál megadott értéket
         :param **kwargs:
            a template-ben megadott html attr és default érték
        """
        self.field_config_label = label
        self.field_config_validators = validators
        self.field_config = kwargs
        super(IntegerField, self).__init__(label, validators, **self.field_config)

    def __call__(self, **kwargs):
        """
         run on calling instance from template,
         :param **kwargs:
            a template-ben megadott html attr és default érték
        """
        """ Van-e mar adat és van-e default kwarg """
        if kwargs['default'] and self.field_config['_form'].frequency_f.data is None:
            self.field_config['_form'].frequency_f.default = kwargs['default']
            self.field_config['_form'].frequency_f.data = kwargs['default']
            """ a form már létre van hozva a  templatenél, ezért újra kell init """
            self.__init__(self.label, self.validators, **self.field_config)
            self.field_config['_form'].process(data=self.field_config['_form'].data)
        return self.meta.render_field(self, kwargs)


