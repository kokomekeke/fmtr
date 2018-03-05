class MeasureException(Exception):
    status_code = 502

    def __init__(self, *args, **kwargs):
        Exception.__init__(self, args, kwargs)
        # TODO: remove
        print('Created measure exception ..................')
        print(args)
        print(kwargs)
        if 'message' not in kwargs.keys():
            self.message = 'Kivétel történt a mérés végrehajtása közben'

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