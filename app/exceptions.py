class MeasureException(Exception):
    pass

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