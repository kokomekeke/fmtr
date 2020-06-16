import logging
import traceback
from datetime import datetime
from flask import current_app

import fmeter
from fmeter.label_map import TypeLabelMap
from fmeter.alert import play_alert


class RuntimeMeasure:
    """
    Can be used to track a length of an operation
    ```
    with RuntimeMeasure() as rm:
        ...
        ...
        ...
    ```
    """
    def __init__(self, pattern='Operation took %s seconds'):
        self.pattern = pattern
        self.begin_timestamp = None
        self.end_timestamp = None

    def __enter__(self):
        self.begin_timestamp = datetime.now()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_timestamp = datetime.now()
        return self

    def __str__(self):
        return self.pattern % (self.end_timestamp - self.begin_timestamp).total_seconds()

    def log(self, *args, **kwargs):
        fmeter.get_kernel().app.logger.info(str(self))


class LoggableMixin:
    EVENT_LOG_SOCKET = "event_log"

    loggers = []

    def __init__(self) -> None:
        super().__init__()
        self.logger = self.create_logger(level=self.kernel.app.config['LOGGING_LEVEL'])

        if self.log_name not in self.loggers:
            if 'LOG_FOLDER' in self.kernel.app.config.keys():
                fh = self.create_file_handler()
                self.logger.addHandler(fh)

            # Add the logger to the collection of loggers
            self.loggers.append(self.log_name)

    @property
    def log_name(self) -> str:
        """
        :return: Textual id of the object.
        """
        return str(self)

    @property
    def kernel(self):
        """
        :return: The Kernel singleton
        """
        return fmeter.get_kernel()

    def create_logger(self, level=logging.DEBUG) -> logging.Logger:
        """
        :param level: Logging level - defaults to DEBUG
        :return: Logger instance
        """
        if 'LOG_FOLDER' in self.kernel.app.config.keys():
            logger = logging.getLogger(self.log_name)
        else:
            logger = logging.getLogger(__name__)
        logger.setLevel(level=level)
        return logger

    def create_file_handler(self, level=logging.DEBUG) -> logging.FileHandler:
        fh = logging.FileHandler(f"{self.kernel.log_path}/{self.log_name}.log")
        fh.setLevel(level=level)
        formatter = logging.Formatter(self.formatter_string)
        fh.setFormatter(formatter)
        return fh

    def log_event(
        self,
        message,
        alert: 'Alert' = None,
        equipment_id=None,
        measure_id=None,
        run_id=None,
        result_id=None,
        event_type=None,
        exception_traceback=None
    ):
        from fmeter.models import EventLog, db_session, EventType
        event_log = EventLog()
        try:

            event_log.timestamp = datetime.now()
            event_log.message = message

            event_log.equipment_id = equipment_id
            event_log.measure_id = measure_id
            event_log.run_id = run_id
            event_log.result_id = result_id
            event_log.type = event_type
            event_log.exception_traceback = exception_traceback

            if alert is not None:
                event_log.alert = alert.to_dict()

                if alert.status is Alert.TOLERANCE_DECISION_TYPE_UNDER:
                    event_log.type = EventType.LIMIT_UNDER
                elif alert.status is Alert.TOLERANCE_DECISION_TYPE_OVER:
                    event_log.type = EventType.LIMIT_OVER

                if alert.status is not Alert.TOLERANCE_DECISION_TYPE_NORMAL:
                    self.logger.warning(event_log)
                    self.kernel.socketio.emit(
                        self.EVENT_LOG_SOCKET,
                        event_log.to_json()
                    )
                    db_session.add(event_log)
                    db_session.commit()
                    
                    if current_app.extensions['is_working'].audio_can_play(equipment_id):
                        if alert.status is Alert.TOLERANCE_DECISION_TYPE_UNDER:
                            play_alert("under.wav")
                        elif alert.status is Alert.TOLERANCE_DECISION_TYPE_OVER:
                            play_alert("over.wav")

            else:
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


class MeasureResultTransformer:

    def __init__(self, query, span, period):
        self.query = query
        self.span = span
        self.period = period

    def d(self):
        for m in self.query():
            pass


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

    def __init__(self, name: str, min_limit: float = None, max_limit: float = None, min_param: str = None,
                 max_param: str = None, wo_chart: bool=False):
        super().__init__()
        self.name = name
        self.max_limit = max_limit
        self.max_param = max_param
        self.min_limit = min_limit
        self.min_param = min_param
        self.wo_chart=wo_chart

        self.status = self.TOLERANCE_DECISION_TYPE_NORMAL
        self.value = None

    @property
    def log_name(self):
        return 'alert'

    def to_dict(self):
        return dict(
            name=self.name,
            max_limit=self.max_limit,
            max_param=self.max_param,
            min_limit=self.min_limit,
            min_param=self.min_param,
            value=self.value,
            status=self.status,
        )

    def max_limit_value(self, parameters) -> float:
        maximum = self.max_limit if self.max_param is None else float(parameters[self.max_param])
        self.max_limit = maximum
        return maximum

    def has_max_limit(self, parameters):
        return self.max_param is not None and self.max_param in parameters and parameters[self.max_param] is not None

    def min_limit_value(self, parameters) -> float:
        minimum = self.min_limit if self.min_param is None else float(parameters[self.min_param])
        self.min_limit = minimum
        return minimum

    def has_min_limit(self, parameters):
        return self.min_param is not None and self.min_param in parameters and parameters[self.min_param] is not None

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
                        try:
                            current_val = self.resolve(data=data[tokens[0]], tokens=tokens[1:])
                        except:
                            current_val = 0

                        return current_val
        except BaseException as e:
            traceback.print_exc()
            raise KeyError('Alert fails, because measurement context not contains "%s" key (available: "%s")' % (
                '.'.join(tokens), list(data.keys()) if isinstance(data, dict) else ''))

    def tolerance_decision(self, parameters, data) -> str:

        value = self.resolve(data=data, tokens=self.name.split('.'))

        if (self.has_max_limit(parameters=parameters) and value > self.max_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            self.value = value
        elif (self.has_min_limit(parameters=parameters) and value < self.min_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            self.value = value
        else:
            alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

        if alert_status is not self.TOLERANCE_DECISION_TYPE_NORMAL:
            self.logger.warning(f"Recorded normal {alert_status}")

        self.status = alert_status

        return alert_status

    def text(self, type):
        type_value = TypeLabelMap('alert').get_label(type)
        return 'Mérés a limit %s: %s nincs a %s-%s tartományban' % (
            type_value,
            self.value,
            self.min_limit if self.min_limit is not None else '*',
            self.max_limit if self.max_limit is not None else '*'
        )

    def __str__(self):
        return self.text(self.status)


class ArrayAlert(Alert):

    def __init__(
            self,
            name: str,
            suffix: str = None,
            min_limit: float = None,
            max_limit: float = None,
            min_param: str = None,
            max_param: str = None
    ):
        super().__init__(
            name=name,
            min_limit=min_limit,
            max_limit=max_limit,
            min_param=min_param,
            max_param=max_param,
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
        value_array = self.resolve(data=data, tokens=self.name.split('.'))
        resolved_array = [self.resolve(value, tokens=self.suffix) if self.suffix is not None else value for value in
                          value_array]
        max_value = max(resolved_array)
        # min_value = min(resolved_array) #nem kel....
        if (self.has_max_limit(parameters=parameters) and max_value > self.max_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            self.value = max_value
        elif (self.has_min_limit(parameters=parameters) and max_value < self.min_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            self.value = max_value
        else:
            alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

        if alert_status is not self.TOLERANCE_DECISION_TYPE_NORMAL:
            self.logger.warning(f"{alert_status} actual alert")

        self.status = alert_status

        return alert_status


class HPArrayAlert(Alert):

    def __init__(
            self,
            name: str,
            suffix: str = None,
            min_limit: float = None,
            max_limit: float = None,
            min_param: str = None,
            max_param: str = None
    ):
        super().__init__(
            name=name,
            min_limit=min_limit,
            max_limit=max_limit,
            min_param=min_param,
            max_param=max_param,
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
        value_array = self.resolve(data=data, tokens=self.name.split('.'))
        resolved_array = [self.resolve(value, tokens=self.suffix) if self.suffix is not None else value for value in
                          value_array]
        max_value = max(resolved_array)
        min_value = min(resolved_array)
        if (self.has_max_limit(parameters=parameters) and max_value > self.max_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_OVER
            self.value = max_value
        elif (self.has_min_limit(parameters=parameters) and min_value < self.min_limit_value(parameters=parameters)):
            alert_status = self.TOLERANCE_DECISION_TYPE_UNDER
            self.value = max_value
        else:
            alert_status = self.TOLERANCE_DECISION_TYPE_NORMAL

        self.logger.warning("%s actual alert" % (alert_status))

        self.status = alert_status

        return alert_status


class BoardTypes:
    TCP_IP = "tcpip"
    GPIB = "gpib"
    SERIAL = "serial"


class AddressPeel:
    def __init__(self, addr):
        self.addr = addr

        if addr[0] == 'T':
            self.board_type = BoardTypes.TCP_IP
        elif addr[0] == 'G':
            self.board_type = BoardTypes.GPIB
        else:
            self.board_type = BoardTypes.SERIAL

    def addr_peel(self):

        if self.board_type == BoardTypes.SERIAL:
            addr = str(self.addr.split('::')[0])
        elif self.board_type == BoardTypes.TCP_IP:
            addr = str(self.addr.split('::')[1])
        else:
            addr = str(self.addr.split('::')[1])

        return addr

    def get_board_no(self):
        if self.board_type == BoardTypes.GPIB:
            num_order = 4
        elif self.board_type == BoardTypes.TCP_IP:
            num_order = 5
        else:
            num_order = None
        try:

            board_name = str(self.addr.split('::')[0])
            i = num_order
            board_no = ""
            while i < len(board_name):
                board_no = board_no+str(board_name[i])
                i += 1

        except IndexError:
            board_no = 0
        return board_no

    def get_board_type(self):
        return self.board_type

    def get_ip_port(self):
        if self.board_type == BoardTypes.SERIAL:

            port = None

        elif self.board_type == BoardTypes.TCP_IP:
            port = str(self.addr.split('::')[2])
        else:
            port = None

        return port

    def serial_addr_peel(self):

        if self.board_type == BoardTypes.SERIAL:

            addr = str(self.addr.split('::')[0])
            ser_addr = '/'+addr.split('/')[1]+'/'+addr.split('/')[2]

        elif self.board_type == BoardTypes.TCP_IP:
            ser_addr = None
        else:
            ser_addr = None

        return ser_addr
