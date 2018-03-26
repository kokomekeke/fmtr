from flask.globals import _request_ctx_stack
from wtforms import Field
from wtforms.widgets import HTMLString


class RenderTemplateWidget(object):
    """
        Base template for every widget
        Enables the possibility of rendering a template
         inside a template with run time options
    """
    template = None
    template_args = None

    def __init__(self, **kwargs):
        self.template_args = kwargs

    def __call__(self, **kwargs):
        ctx = _request_ctx_stack.top
        jinja_env = ctx.app.jinja_env

        template = jinja_env.get_template(self.template)
        args = self.template_args.copy()
        args.update(kwargs)
        return template.render(args)

class FieldTextWidget(RenderTemplateWidget):
    template = 'widgets/text-widget.html'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def __call__(self, **kwargs):
        """ create dict labels based on form """

        # kwargs['data_type'] = label_columns
        # kwargs['data_min'] = form_fields
        # kwargs['data_max'] = search_filters
        return super().__call__(**kwargs)

class CheckBoxWidget(RenderTemplateWidget):

    template = 'widgets/checkbox-widget.html'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def __call__(self, **kwargs):
        """ create dict labels based on form """

        # kwargs['data_type'] = label_columns
        # kwargs['data_min'] = form_fields
        # kwargs['data_max'] = search_filters
        return super().__call__(**kwargs)

class GlobalVarWidget(object):



    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def __call__(self, field: Field, **kwargs):
        if 'value' not in kwargs:
            kwargs['value'] = field._value()

        # print('--------------------------------------------------------------------------')
        # print('--------------------------------------------------------------------------')
        # print(field)

        key = field.name
        from app.models import GlobalVar
        variable_entity = GlobalVar.get(key=key)
        return HTMLString('<input name="%s" type="hidden" value="%s"><label>%s</label>' % (
            variable_entity.slug,
            variable_entity.id,
            variable_entity.value
        ))