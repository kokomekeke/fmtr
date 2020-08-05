class DisableFunctionException(Exception):

    def __init__(self):
        super().__init__('Ez a funkcionalitás ki van kapcsolva a szerveren.')


class MeasureException(Exception):
    status_code = 502

    def __init__(self, *args, **kwargs):
        Exception.__init__(self, args, kwargs)
        
        if 'message' not in kwargs.keys():
            self.message = 'Kivétel történt a mérés végrehajtása közben'
        else:
            self.message = kwargs['message']

    def to_dict(self) -> dict:
        return dict(message=self.message)

    def __str__(self):
        return self.message


class CommunicationError(Exception):
    """
    Communication error happened during measure
    """
    status_code = 502

    def __index__(self) -> int:
        from fmeter.models import EventType
        return EventType.COMMUNICATION_ERROR

    def __init__(self, cause=None, message="Error happened during communication"):
        Exception.__init__(self)
        self.cause = cause
        self.message = message if message is not None else str(cause)

    def to_dict(self):
        rv = dict()
        rv['message'] = self.message
        return rv

    def __str__(self):
        return self.message


class OpenError(Exception):
    """
    Open error happened during measure
    """
    status_code = 502

    def __index__(self) -> int:
        from fmeter.models import EventType
        return EventType.OPEN_RESOURCE_ERROR

    def __init__(self, cause=None, message="Error happened during opening resource"):
        Exception.__init__(self)
        self.cause = cause
        self.message = message if message is not None else str(cause)

    def to_dict(self):
        rv = dict()
        rv['message'] = self.message
        return rv

    def __str__(self):
        return self.message


class PersistenceException(Exception):
    """
    Exception for application wide fails, which demands the application shutdown.
    """
    status_code = 501

    def __init__(self, cause=None, message=None):
        Exception.__init__(self)
        self.cause = cause
        self.message = message if message is not None else str(cause)

    def to_dict(self):
        rv = dict()
        rv['message'] = self.message
        return rv

    def __str__(self):
        return self.message


class ExportException(Exception):
    """
    Exception for application wide fails, which demands the application shutdown.
    """
    status_code = 501

    def __init__(self, cause=None, message=None):
        Exception.__init__(self)
        self.cause = cause
        self.message = message if message is not None else str(cause)

    def to_dict(self):
        rv = dict()
        rv['message'] = self.message
        return rv

    def __str__(self):
        return self.message


class ApplicationException(Exception):
    """
    Exception for application wide fails, which demands the application shutdown.
    """
    status_code = 501

    def __init__(self, cause=None, message=None):
        Exception.__init__(self)
        self.cause = cause
        self.message = message if message is not None else str(cause)

    def to_dict(self):
        rv = dict()
        rv['message'] = self.message
        return rv

    def __str__(self):
        return self.message
