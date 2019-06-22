import re
from contextlib import contextmanager
from flask import Flask
from app.common import LoggableMixin


class FlaskService(LoggableMixin):
    """
    Implements the documented way of registering as a Flask extension / ( Service )
    """
    def __init__(self, app: Flask = None):
        LoggableMixin.__init__(self)

        self.app = app  # Proxy to app instance
        self.enabled = True  # flag to enable / disable service

        if app:
            self.init_app(app)

    def init_app(self, app):
        # Registering as an application
        if not hasattr(app, 'extensions'):
            app.extensions = {}

        app.extensions[str(self)] = self
        self.app = app  # Proxy to app instance

    def __str__(self):
        """
        Textual id of instances of service should be overridden by subclass
        :return:
        """
        return '<FlaskService>'

    @property
    def log_name(self) -> str:
        """
        :return: Generating name used for LoggableMixin file handler
        """

        def convert_to_snake_case(input_string: str):
            """
            :param input_string:
            :return: str converted to snake_case
            """
            s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', input_string)
            return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

        if str(self).startswith('<') and str(self).endswith('>'):
            return convert_to_snake_case(str(self)[1:-1])  # Stripping the "< >"
        else:
            return convert_to_snake_case(str(self))

    @contextmanager
    def db_context(self):
        """Provide a transactional scope around a series of operations."""
        session = self.app.extensions['<DbHandlerService>']
        try:
            yield session
            session.commit()
        except BaseException:
            session.rollback()
            raise
        finally:
            session.close()

    @property
    def info(self) -> dict:
        """
        Info dict about the current state of the service
        Can be overridden but base class attr must be included
        """
        return dict(
            name=str(self),
            enabled=self.enabled
        )
