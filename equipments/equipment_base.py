import platform
import time
import threading

from flask_socketio import disconnect

from app.common import LoggableMixin

print('IMPORT EQUIPMENTS.EQUIPMENT_BASE')

from pyvisa.resources import Resource

import app
from app.exceptions import MeasureException

kernel = app.kernel()


# TODO áthelyezni a kernelhez.


class Equipment(LoggableMixin):
    resource_manager = None
    instance = None  # type: Resource
    logging_enabled = False

    # TODO: rendesen kellene az adressseket végig megadni
    def resolve_serial_address_platform_independent(self, address_part='ASRL/dev/ttyS1'):
        """
        Workaround a PyVisa sim soros port olvasasi problemajara

        https://bitbucket.org/sgx/fmeter/issues/688/ek895-soros-port-elnevezes-valtoztatas

        :param address_part:
        :return:
        """

        try:
            if ((kernel.environment) != ('deployment' or 'production')):
                serial_port = address_part.replace('ASRL', '').replace('::INSTR', '')
                if platform.platform() == 'win32' or (
                        kernel.app.config['VISA_BACKEND'] != '@py' or kernel.app.config['VISA_BACKEND'] != '@ni'):
                    digits = [s for s in serial_port.split('ttyS') if s.isdigit()]
                    platform_dependent_port = digits[0]
                else:
                    platform_dependent_port = serial_port

                serial_resource_name = 'ASRL%s::INSTR' % platform_dependent_port

                self.logger.warning(
                    'Resolved serial resource name[visa-backend="%s", platform="%s", environment="%s"]: "%s" -> "%s"' % (
                        platform.platform(),
                        kernel.app.config['VISA_BACKEND'],
                        kernel.environment,
                        address_part,
                        serial_resource_name
                    ))
            else:
                serial_resource_name = '%s::INSTR' % address_part



            return serial_resource_name
        except BaseException as e:
            self.logger.error('Serial addres resolving not succeed: %s -> %s, %s, %s' % (
                address_part, str(e), platform.platform(), kernel.app.config['VISA_BACKEND']))

    def __init__(self, **kwargs) -> None:
        super().__init__()

        if Equipment.resource_manager is None:
            Equipment.resource_manager = kernel.service('rm')
        self.name = kwargs['name'] if 'name' in kwargs else None
        self.terminated = False
        self.exited = True

    @property
    def distinguised_name(self) -> str:
        return str(self.__class__.__name__)

    def config(self, parameters):
        self.logger.info('[%s] config %s' % (app.kernel().environment, parameters))

    def set_measure_schedule(self, sch_star, sch_typ):
        self.logger.info('[%s] schedule %s' % (app.kernel().environment, sch_star, sch_typ))
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters, measurement_service):
        self.logger.info('[%s] measure "%s"' % (app.kernel().environment, parameters))

    def write_instance(self, command):
        self.logger.info('[%s] write "%s"' % (app.kernel().environment, command))
        self.instance.write(command)

    def wait_for_srq(self):
        self.logger.info('[%s] write "%s"' % (app.kernel().environment, 'srq waiting'))
        self.instance.srq_wait()

    def read_instance(self):
        result = self.instance.read()
        self.logger.info('[%s] read "%s"' % (app.kernel().environment, str(result)))
        return result

    def query_instance(self, command):
        result = self.instance.query(command)
        self.logger.info('[%s] query "%s" -> "%s"' % (app.kernel().environment, command, str(result)))
        return result

    def enable_logging(self):
        self.logging_enabled = True

    def disable_logging(self):
        self.logging_enabled = False

    def check_parameters(self, required_keys, parameters):
        # Validation should be done on the given parameters
        # to make sure all the needed values are given
        missing_keys = []
        for key in required_keys:
            if key not in parameters:
                missing_keys.append(key)

        if len(missing_keys):
            raise MeasureException(
                message=('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys)))

    def delay_blocking(self, delay, delay_name=None, **kwargs):
        """ Kill prev. running cntdown """
        self.terminate_delay_gracefully()
        self.terminated = False
        self.exited = False

        elapsed_time = 0

        """ Fallback default if delay_name not defiend by call """
        if delay_name is None:
            delay_name = "Hátralévő idő"

        while elapsed_time <= delay and delay - elapsed_time >= 0 and not self.terminated:
            socket = app.kernel().socketio
            socket.emit('m_' + self.name, dict(
                context=dict(current_delay_time=delay - elapsed_time, current_delay_name=delay_name),
                **kwargs
            ))
            self.logger.warning('Left %s from delay %s' % (delay - elapsed_time, delay_name))
            elapsed_time += 1
            time.sleep(1)
        self.exited = True

    def delay_non_blocking(self, delay, delay_name=None, **kwargs):
        delay_thread = threading.Thread(target=self.delay_blocking, args=([delay, delay_name]), kwargs=kwargs)
        delay_thread.daemon = True
        delay_thread.start()

    def terminate_delay(self):
        self.terminated = True

    def terminate_delay_gracefully(self):
        """ Set terminate flag """
        self.terminate_delay()
        """ Wait for termination and check for exited flag """
        while not self.exited:
            time.sleep(0.1)
