from wtforms import IntegerField


class IntegerFieldWithDefault(IntegerField):
    def __init__(self, label=None, validators=None, **kwargs):
        """
         :param label, validators:
            eltárolja késöbbre a confignál megadott értéket
         :param **kwargs:
            a template-ben megadott html attr és default érték
        """
        self.field_config_label = label
        self.field_config_validators = validators
        self.field_config = kwargs
        # TODO: form file-ba is lehessen defaultot állítani, de ezt felülírja a template
        super(IntegerField, self).__init__(label, validators, **self.field_config)

    def __call__(self, **kwargs):
        """
         Templatebe instance meghívásánál fut le
         :param **kwargs:
            a template-ben megadott html attr és default kwarg
        """
        """ Van-e mar adat és van-e default kwarg """
        if kwargs['default'] and self.field_config['_form'].frequency_f.data is None:
            # TODO: .frequency_f. ne legyen hardcodeolva
            self.field_config['_form'].frequency_f.default = kwargs['default']
            self.field_config['_form'].frequency_f.data = kwargs['default']
            """ a form már létre van hozva a  templatenél, ezért újra kell init """
            self.__init__(self.label, self.validators, **self.field_config)
            self.field_config['_form'].process(data=self.field_config['_form'].data)
        return self.meta.render_field(self, kwargs)


