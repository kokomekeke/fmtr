import re
from contextlib import contextmanager
from flask import Flask
from flask import jsonify
from flask_babel import (
    force_locale,
    gettext
)
from fmeter.common import LoggableMixin


class FlaskExtension(LoggableMixin):
    """
    Implements the documented way of registering as a Flask extension / ( Service )
    """
    def __init__(self, app: Flask = None):
        LoggableMixin.__init__(self)

        self.app = app  # Proxy to fmeter instance
        self.enabled = True  # flag to enable / disable service

        if app:
            self.init_app(app)

    def init_app(self, app: Flask):
        # Registering as an application
        if not hasattr(app, 'extensions'):
            app.extensions = {}

        app.extensions[self.slug] = self
        self.app = app  # Proxy to fmeter instance

        self.app.add_url_rule(
            rule=f"/api/services/{self.slug}",
            endpoint=f"api_{self.slug}_state",
            view_func=lambda: jsonify(self.state),
        )

        self.app.add_url_rule(
            rule=f"/api/services/{self.slug}/toggle",
            endpoint=f"api_{self.slug}_toggle",
            view_func=self.toggle
        )

        self.app.logger.info(f"{self.slug} instance created")

    def __str__(self):
        """
        Textual id of instances of service should be overridden by subclass
        :return:
        """
        return f'<{self.__class__.__name__}>'

    @property
    def name(self) -> str:
        return self.__class__.__name__

    @property
    def slug(self) -> str:
        def convert_to_snake_case(input_string: str):
            """
            :param input_string:
            :return: str converted to snake_case
            """
            s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', input_string)
            return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

        return convert_to_snake_case(self.__class__.__name__)

    @property
    def log_name(self) -> str:
        """
        :return: Generating name used for LoggableMixin file handler
        """
        return self.slug

    @contextmanager
    def db_context(self):
        """Provide a transactional scope around a series of operations."""
        session = self.app.extensions['db_handler']
        try:
            yield session
            session.commit()
        except BaseException:
            session.rollback()
            raise
        finally:
            session.close()

    @property
    def socketio(self):
        return self.app.extensions['socketio']

    @property
    def state(self) -> dict:
        """
        Info dict about the current state of the service
        Can be overridden but base class attr must be included
        """
        return {
            'name':    str(self),
            'enabled': self.enabled
        }

    def toggle(self):
        self.enabled = not self.enabled
        return jsonify({
            'message': gettext('Successfully toggled service!'),
            'enabled': self.enabled
        })

    def localize(self, *args, **kwargs) -> str:
        """
        Provides option translate string without Flask request
        Provides option translate string without Flask request
        :param string_to_translate: 
        :return: 
        """
        with self.app.test_request_context():
            with force_locale(self.app.config.get('BABEL_DEFAULT_LOCALE', 'en')):
                return gettext(*args, **kwargs)
