import logging
from datetime import datetime

import app


class LoggableMixin(object):
    loggers = []

    EVENT_LOG_SOCKET = 'event_log'

    def __init__(self) -> None:
        super().__init__()
        self.logger = self.create_logger()

        if self.distinguised_name not in self.loggers:
            if ('LOG_FOLDER' in app.kernel().app.config.keys()):
                fh = self.create_file_handler()
                self.logger.addHandler(fh)
            self.loggers.append(self.distinguised_name)
        # app.kernel().app.logger.addHandler(fh)
        # app.kernel().app.logger.addHandler(self.logger)

    def create_logger(self, level=logging.DEBUG) -> logging.Logger:
        if ('LOG_FOLDER' in app.kernel().app.config.keys()):
            logger = logging.getLogger(self.distinguised_name)
        else:
            logger = logging.getLogger(__name__)
        logger.setLevel(level=level)
        return logger

    def create_file_handler(self, level=logging.DEBUG) -> logging.FileHandler:
        fh = logging.FileHandler('%s/%s.log' % (app.kernel().app.config['LOG_FOLDER'], self.distinguised_name))
        fh.setLevel(level=level)
        formatter = logging.Formatter(self.formatter_string)
        fh.setFormatter(formatter)
        return fh

    def log_event(self, message, alert):
        event_log = EventLog(
            timestamp=datetime.now(),
            message=message,
            alert=alert
        )
        self.logger.info(event_log)
        socket = app.kernel().socketio
        socket.emit(self.EVENT_LOG_SOCKET, event_log.to_json())
        return event_log

    @property
    def formatter_string(self) -> str:
        return '[%(asctime)s] %(processName)s:%(threadName)s[%(thread)s] %(levelname)s in %(module)s.%(funcName)s.%(lineno)s: %(message)s'

    @property
    def distinguised_name(self) -> str:
        """
        Textual id of the queue.
        :return:
        """
        return str(self)


class Alert(LoggableMixin):
    """
    Riasztas, ami meghatároz eg toleranciatartomanyt
    """

    TOLERANCE_DECISION_TYPE_OVER = 'over'
    TOLERANCE_DECISION_TYPE_UNDER = 'under'
    TOLERANCE_DECISION_TYPE_NORMAL = 'normal'

    TOLERANCE_DECISION_TYPES = [
        (TOLERANCE_DECISION_TYPE_OVER, 'Over'),
        (TOLERANCE_DECISION_TYPE_NORMAL, 'Normal'),
        (TOLERANCE_DECISION_TYPE_UNDER, 'Under'),
    ]

    def __init__(self, name: str, min_limit: float = 0.0, max_limit: float = 1.0, min_param: str = None,
                 max_param: str = None):
        super().__init__()
        self.name = name
        self.max_limit = max_limit
        self.max_param = max_param
        self.min_limit = min_limit
        self.min_param = min_param

    @property
    def distinguised_name(self):
        return 'alert'

    def tolerance_decision(self, parameters, data) -> str:
        maximum = self.max_limit if self.max_param is None else parameters[self.max_param]
        minimum = self.min_limit if self.min_param is None else parameters[self.min_param]

        if self.name in data.keys():
            if (data[self.name] > maximum):
                alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            elif (data[self.name] < minimum):
                alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            else:
                alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

            self.logger.warning("%s actual alert" % (alert_status))

            return alert_status
        else:
            raise KeyError('Alert fails, because measurement context not contains "%s" key')

class ArrayArray(Alert):

    def tolerance_decision(self, parameters, data):
        maximum = self.max_limit if self.max_param is None else parameters[self.max_param]
        minimum = self.min_limit if self.min_param is None else parameters[self.min_param]

        if self.name in data.keys():
            max_value = max(data[self.name])
            min_value = min(data[self.name])
            if (max_value > maximum):
                alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            elif (min_value < minimum):
                alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            else:
                alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

            self.logger.warning("%s actual alert" % (alert_status))
    
            return alert_status
        else:
            raise KeyError('Alert fails, because measurement context not contains "%s" key')


class EventLog():
    """
    Esemeny naplo entitas, tarolja az egyes riasztasokhoz tarsitott perzisztalt naploesemenyeket.
    """

    def __init__(self, timestamp, alert=None, message=None, approved=False):
        self.timestamp = timestamp
        self.alert = alert
        self.message = message
        self.approved = approved

    def to_json(self):
        return dict(
            timestamp=self.timestamp,
            message=self.message,
            approved=self.approved
        )
