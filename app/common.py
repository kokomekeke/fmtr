import logging
import traceback
from datetime import datetime

import app
from app.label_map import TypeLabelMap
from app.models import EventLog, db_session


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

    def log_event(self, message, alert, equipment_id=None, measure_id=None, run_id=None, result_id=None):
        event_log = EventLog()
        event_log.timestamp = datetime.now()
        event_log.message = message
        event_log.alert = alert.to_dict()
        event_log.equipment_id = equipment_id
        event_log.measure_id = measure_id
        event_log.run_id = run_id
        event_log.result_id = result_id

        try:
            self.logger.warning(event_log)
            socket = app.kernel().socketio
            socket.emit(self.EVENT_LOG_SOCKET, event_log.to_json())
            db_session.add(event_log)
            db_session.commit()
        except BaseException as e:
            self.logger.error(e)
            traceback.print_exc()
        finally:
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

    def to_dict(self):
        return dict(
            name=self.name,
            max_limit=self.max_limit,
            max_param=self.max_param,
            min_limit=self.min_limit,
            min_param=self.min_param,
        )

    def max_limit_value(self, parameters) -> float:
        maximum = float(self.max_limit if self.max_param is None else parameters[self.max_param])
        return maximum

    def min_limit_value(self, parameters) -> float:
        minimum = float(self.min_limit if self.min_param is None else parameters[self.min_param])
        return minimum

    def resolve(self, data, tokens=None) -> float:

        try:
            if tokens is None:
                return float(data[self.name])
            else:
                if len(tokens) == 0:
                    return float(data)
                else:
                    if isinstance(data, list):
                        return self.resolve(data=data[int(tokens[0])], tokens=tokens[1:])
                    else:
                        return self.resolve(data=data[tokens[0]], tokens=tokens[1:])
        except BaseException as e:
            traceback.print_exc()
            raise KeyError('Alert fails, because measurement context not contains "%s" key (available: "%s")' % (
                '.'.join(tokens), list(data.keys()) if isinstance(data, dict) else ''))

    def tolerance_decision(self, parameters, data) -> str:
        maximum = self.max_limit_value(parameters=parameters)
        minimum = self.min_limit_value(parameters=parameters)
        value = self.resolve(data=data, tokens=self.name.split('.'))
        if (value > maximum):
            alert_status = self.TOLERANCE_DECISION_TYPE_OVER
        elif (value < minimum):
            alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
        else:
            alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

        self.logger.warning("%s actual alert" % (alert_status))

        return alert_status

    def text(self, type):
        type_value = TypeLabelMap('alert').get_label(type)
        return 'Mérés a limit %s' % type_value


class ArrayAlert(Alert):

    def __init__(
            self,
            name: str,
            suffix: str,
            min_limit: float = 0.0,
            max_limit: float = 1.0,
            min_param: str = None,
            max_param: str = None
    ):
        super().__init__(
            name=name,
            min_limit=min_limit,
            max_limit=max_limit,
            min_param=min_param,
            max_param=max_param
        )
        self.suffix = suffix

    def resolve(self, data, tokens=None):

        try:
            if tokens is None:
                return data[self.name]
            else:
                if len(tokens) == 0:
                    return data
                else:
                    if isinstance(data, list):
                        return self.resolve(data=data[int(tokens[0])], tokens=tokens[1:])
                    else:
                        return self.resolve(data=data[tokens[0]], tokens=tokens[1:])
        except BaseException as e:
            traceback.print_exc()
            raise KeyError('Alert fails, because measurement context not contains "%s" key (available: "%s")' % (
                '.'.join(tokens), list(data.keys()) if isinstance(data, dict) else ''))

    def tolerance_decision(self, parameters, data) -> str:
        maximum = self.max_limit_value(parameters=parameters)
        minimum = self.min_limit_value(parameters=parameters)
        value_array = self.resolve(data=data, tokens=self.name.split('.'))

        resolved_array = [self.resolve(value, tokens=self.suffix) for value in value_array]

        max_value = max(resolved_array)
        min_value = min(resolved_array)
        if (max_value > maximum):
            alert_status = self.TOLERANCE_DECISION_TYPE_OVER
        elif (min_value < minimum):
            alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
        else:
            alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

        self.logger.warning("%s actual alert" % (alert_status))

        return alert_status


class AndrisAlert(Alert):
    """
    Riasztas, ami meghatároz eg toleranciatartomanyt
    """
    print("begin alert:")

    TOLERANCE_DECISION_TYPE_OVER = 'over'
    TOLERANCE_DECISION_TYPE_UNDER = 'under'
    TOLERANCE_DECISION_TYPE_NORMAL = 'normal'

    TOLERANCE_DECISION_TYPES = [
        (TOLERANCE_DECISION_TYPE_OVER, 'Over'),
        (TOLERANCE_DECISION_TYPE_NORMAL, 'Normal'),
        (TOLERANCE_DECISION_TYPE_UNDER, 'Under'),
    ]

    def __init__(self, name: str, name_second: str, name_third: str, min_limit: float = 0.0, max_limit: float = 1.0,
                 min_param: str = None,
                 max_param: str = None):
        super().__init__(name=name, min_param=min_param, min_limit=min_limit, max_param=max_param, max_limit=max_limit)
        self.name = name
        self.name_second = name_second
        self.name_third = name_third
        self.max_limit = max_limit
        self.max_param = max_param
        self.min_limit = min_limit
        self.min_param = min_param
        print('calculate alert:' + str(self.min_param))

    @property
    def distinguised_name(self):
        return 'alert'

    def tolerance_decision(self, parameters, data) -> str:
        maximum = self.max_limit if self.max_param is None else parameters[self.max_param]
        minimum = self.min_limit if self.min_param is None else parameters[self.min_param]

        if self.name in data.keys():
            if self.name in data.keys():
                if self.name_second == "" and self.name_third == "":
                    self.rec_level = float(data[self.name])
                elif self.name_third == "":
                    try:
                        self.rec_level = float(data[self.name][self.name_second])
                    except TypeError:
                        self.rec_level = float(data[self.name][int(self.name_second)])
                else:
                    try:
                        self.rec_level = (data[self.name][self.name_second])
                    except TypeError:
                        self.rec_level = (data[self.name][int(self.name_second)])
                    try:
                        self.rec_level = float(self.rec_level[(self.name_third)])
                    except TypeError:
                        self.rec_level = float(self.rec_level[int(self.name_third)])

            print('calculate alert in decision:' + str(self.rec_level))
            if (self.rec_level > maximum):
                alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            elif (self.rec_level < minimum):
                alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            else:
                alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

            self.logger.warning("%s actual alert" % (alert_status))
            print("curret alert:" + str(alert_status))

            return alert_status
        else:
            raise KeyError('Alert fails, because measurement context not contains "%s" key')


class AndrisArrayAlert(AndrisAlert):

    def tolerance_decision(self, parameters, data):
        maximum = self.max_limit if self.max_param is None else parameters[self.max_param]
        minimum = self.min_limit if self.min_param is None else parameters[self.min_param]

        if self.name in data.keys():
            if self.name_second == "" and self.name_third == "":
                self.rec_level = (data[self.name])
            elif self.name_third == "":
                try:
                    self.rec_level = (data[self.name][self.name_second])
                except TypeError:
                    self.rec_level = (data[self.name][int(self.name_second)])
            else:
                try:
                    self.rec_level = (data[self.name][self.name_second])
                except TypeError:
                    self.rec_level = (data[self.name][int(self.name_second)])
                try:
                    self.rec_level = (self.rec_level[(self.name_third)])
                except TypeError:
                    self.rec_level = (self.rec_level[int(self.name_third)])

            max_value = float(max([float(d['y']) for d in self.rec_level]))

            print('array elemets:' + str(max_value))

            # min_value = min(self.rec_array)
            if (max_value > maximum):
                alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            elif (max_value < minimum):
                alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            else:
                alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

            self.logger.warning("%s actual alert" % (alert_status))

            return alert_status
        else:
            raise KeyError('Alert fails, because measurement context not contains "%s" key')
