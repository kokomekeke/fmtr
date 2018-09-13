print('IMPORT APP.FORMS.VALIDATORS')
from flask import current_app
from wtforms.validators import ValidationError


class GreaterThan(object):
    """
    Compares the values of two fields.

    :param fieldname:
        The name of the other field to compare to.
    :param message:
        Error message to raise in case of a validation error. Can be
        interpolated with `%(other_label)s` and `%(other_name)s` to provide a
        more helpful error.
    """
    def __init__(self, fieldname, allow_equal=False, message=None):
        current_app.logger.info("initing greater than validator")
        self.fieldname = fieldname
        self.message = message
        self.allow_equal = allow_equal

    def __call__(self, form, field):
        print("calling greater than validator")
        try:
            other = form[self.fieldname]
        except KeyError:
            raise ValidationError(field.gettext("Invalid field name '%s'.") % self.fieldname)
        if field.data < other.data or (not self.allow_equal and field.data == other.data):
            d = {
                'other_label': hasattr(other, 'label') and other.label.text or self.fieldname,
                'other_name': self.fieldname
            }
            message = self.message
            if message is None:
                message = field.gettext('Field must be greater than %(other_name)s.')

            raise ValidationError(message % d)

class SmallerThan(object):
    """
    Compares the values of two fields.

    :param fieldname:
        The name of the other field to compare to.
    :param message:
        Error message to raise in case of a validation error. Can be
        interpolated with `%(other_label)s` and `%(other_name)s` to provide a
        more helpful error.
    """
    def __init__(self, fieldname, allow_equal=False, message=None):
        current_app.logger.info("initing greater than validator")
        self.fieldname = fieldname
        self.message = message
        self.allow_equal = allow_equal

    def __call__(self, form, field):
        print("calling greater than validator")
        try:
            other = form[self.fieldname]
        except KeyError:
            raise ValidationError(field.gettext("Invalid field name '%s'.") % self.fieldname)
        if field.data > other.data or (not self.allow_equal and field.data == other.data):
            d = {
                'other_label': hasattr(other, 'label') and other.label.text or self.fieldname,
                'other_name': self.fieldname
            }
            message = self.message
            if message is None:
                message = field.gettext('Field must be greater than %(other_name)s.')

            raise ValidationError(message % d)

class GreaterThanValue(object):
    """
    Compares the values of two fields.

    :param value:
        The value to compare to.
    :param message:
        Error message to raise in case of a validation error. Can be
        interpolated with `%(other_label)s` and `%(other_name)s` to provide a
        more helpful error.
    """
    def __init__(self, value, allow_equal=False, message=None):
        print("initin greater than value validator")
        self.value = value
        self.message = message
        self.allow_equal = allow_equal

    def __call__(self, form, field):
        print("calling greter than value operator")
        if field.data < self.value or (not self.allow_equal and field.data == self.value):
            d = {
                'value': self.value
            }
            message = self.message
            if message is None:
                message = field.gettext('Field must be greater than %(value)s.')

            raise ValidationError(message % d)