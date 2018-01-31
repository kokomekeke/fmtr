import visa
# import eth_gpib_thread
from flask import current_app
from pyvisa.resources import Resource
import datetime
import app
from app.exceptions import MeasureException, ApplicationException
import eth_gpib
import logging

kernel = app.kernel()


# TODO áthelyezni a kernelhez.
def instantiate_resource_manager(backend):
    """
    Resource manager instantiation and exception handling forthe VISA subsystem.
    :param backend:
    :return:
    """
    try:
        rm = visa.ResourceManager(backend)
        logging.info('Instantiated VISA resource manager with backend %s' % backend)
    except OSError as e:
        raise ApplicationException(e, backend)
    return rm


class Equipment:
    resource_manager = instantiate_resource_manager(current_app.config.VISA_BACKEND)

    # eth_gpib.ResourceManager.gpib_virtual_pipe(self=1,ip_address='10.0.2.4',port='1234')
    # eth_gpib.ResourceManager.gpib_virtual_pipe(self=1, ip_address='10.0.2.4', port='1234') #provide for the gpib-eth adapter the pipe
    if kernel.environment == 'development' or kernel.environment == 'dynamicdb':
        resource_manager = visa.ResourceManager('equipments/fmeter.yaml@sim')
    elif kernel.environment == 'production':
        resource_manager = visa.ResourceManager('equipments/fmeter.yaml@sim')
    else:
        resource_manager = None

    instance = None  # type: Resource
    logging_enabled = False

    def config(self, parameters):

        pass

    def measure(self, parameters):
        pass

    def write_instance(self, command):
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    command=command,
                    environment=app.kernel().environment
                )) + "\n")
            log.close()
        self.instance.write(command)

    def read_instance(self):
        result = self.instance.read()
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),

                    environment=app.kernel().environment,
                    result=str(result)
                )) + "\n")
            log.close()
        return result

    def query_instance(self, command):
        result = self.instance.query(command)
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    command=command,
                    environment=app.kernel().environment,
                    result=str(result)
                )) + "\n")
            log.close()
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
            raise MeasureException('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys))
